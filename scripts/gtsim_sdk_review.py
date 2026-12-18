"""Prepare a human-reviewed DSL delta and compare two validated Tile programs.

The output of inventory is not a receipt. Author the mapping using Device TIR,
source and PASM. Only the adaptor may lower the signed-off operations.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re

from gtsim_copy_waits import unique_keys
from gtsim_region_schema import require
from gtsim_region_memory import union
from gtsim_sdk_pairs import instructions, scan
from gtsim_sdk_refine import check_coverage


def data(path):
    raw = path.read_bytes()
    return gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path):
    return json.loads(data(path),object_pairs_hook=unique_keys)


def private_access_candidates(lines, first, last):
    """Flag candidate stack operations without asserting a route or dynamic count."""
    reads, writes = [], []
    for n, op, args in instructions(lines, first, last):
        if op.startswith("vmem.ld.") and (op.endswith(".ga.p") or "%tid" in args):
            reads.append(n)
        if op.startswith("vmem.st.") and (op.endswith(".ga.p") or "%tid" in args):
            writes.append(n)
    return dict(static_read_lines=reads, static_write_lines=writes,
                needs_review=bool(reads or writes),
                scope="Candidate private accesses only. Check HG, stack base and active lanes. "
                      "No dynamic count or cache route established.")


def inventory(dsl, asm):
    a = dsl['analysis']
    binding = a['copy_calibration']
    kernel = binding['kernel']
    lines = asm.decode().splitlines()
    hits = [n for n,l in enumerate(lines,1) if re.fullmatch(
        r'\s*'+re.escape(kernel)+r':\s*(?:;.*)?',l)]
    require(len(hits)==1,'missing or ambiguous kernel')
    first = hits[0]
    last = next((n for n,l in enumerate(lines[first:],first+1)
                 if re.match(r'^\s*(?:\.(?:size|section|kernel|type|globl)\s|[a-zA-Z_]\w*:)',l)
                 and not re.match(r'^\s*BB\d+_\d+:',l)),len(lines)+1)-1
    items = scan(lines,first,last)
    items["private_candidates"] = private_access_candidates(lines,first,last)
    origins = defaultdict(list)
    family = dsl.get('schema') == 'gtsim.region.family.v1'
    for phase in ([] if family else dsl['phases']):
        for r in phase['regions']:
            origin = a['region_origins'].get(r['id'])
            if origin:
                origins[origin].append(dict(region=r['id'],template=r['template'],
                                            iterations=phase['iterations']))
    return dict(kernel=kernel, bundle_sha256=binding['bundle_sha256'], pasm_sha256=sha(asm),
                scope='static candidates only; no inferred binding, branch or loop frequency',
                lines=[first,last],copies=binding['origins'], origins=dict(origins),
                device_operations=[] if family else a['implementation']['operations'],**items)


def footprint(t):
    groups = defaultdict(list)
    for op in t['operations']:
        if op['kind']=='memory':
            key = (op['allocation'],op['access'],op['path'],tuple(op.get('shift',[0]*5)))
            groups[key].extend(op['ranges'])
    return {k:union(v) for k,v in groups.items()}


def indexed_replay(base, checked, report, inputs):
    """Accept chunk_stream to DAG only by exactly reconstructing each indexed site."""
    from copy import deepcopy
    from gtsim_sdk_refine import refine
    b = checked['analysis']
    specs = {k:v for k,v in b['copy_calibration'].get('refinements',{}).items()
             if v.get('kind')=='indexed'}
    if not specs:
        return {}
    require(inputs is not None and sha(inputs.read_bytes())==report['inputs_sha256'],
            'indexed replay needs the exact --inputs file')
    expected = deepcopy(base)
    refine(expected,specs,load(inputs))
    summary = expected['analysis']['sdk_refinements']
    require(all(v==b['sdk_refinements'].get(k) for k,v in summary.items()),
            'indexed coverage mismatch')
    origins = expected['analysis']['region_origins']
    targets = {r['template'] for p in expected['phases'] for r in p['regions']
               if origins.get(r['id']) in specs}
    return {t['id']:t for t in expected['templates'] if t['id'] in targets}


def compare(base, checked, ref, test, inputs=None):
    """A restricted equivalence check for same-tiling, memory-preserving edits."""
    for field in ('arch','memory_model','grid','launch_origin','cta','lanes','swizzle','allocations','views'):
        require(base.get(field)==checked.get(field),f'changed contract: {field}')
    a, b = base['analysis'],checked['analysis']
    require(a['copy_calibration']['mode']=='standard','expected a standard baseline')
    check_coverage(b)
    require(a['region_origins']==b['region_origins'],'origin mapping changed')
    for field in ('bundle_sha256','kernel','target','tilelang'):
        require(a['copy_calibration'][field]==b['copy_calibration'][field],f'changed {field}')
    require(all(ref[k]==test[k] for k in ('input_sha256','kernel','inputs_sha256','cache_library_sha256'))
            and ref['profile_sha256']==test['profile_sha256'] and
            ref['effective_parameters']==test['effective_parameters'] and
            ref['implementation_sha256']==test['implementation_sha256'],'changed simulator/profile')
    x,y = ref['accounting']['work'],test['accounting']['work']
    for k in x.keys() | y.keys():
        if k.startswith(('useful_', 'bytes:', 'logical_bytes:write','requested_bytes:write','cube_')):
            require(x.get(k)==y.get(k),'unexplained work change: '+k)
    require(len(base['phases'])==len(checked['phases']),'phase count changed')
    added = []
    for p,q in zip(base['phases'],checked['phases']):
        require(dict(p,regions=[])==dict(q,regions=[]) and len(p['regions'])==len(q['regions']),
                'phase geometry changed')
        for old,new in zip(p['regions'],q['regions']):
            require(dict(old,depends=[])==dict(new,depends=[]) and
                    all(dep in new['depends'] for dep in old['depends']), 'changed region or removed edge')
            for dep in new['depends']:
                if dep not in old['depends']:
                    added.append(dict(region=new['id'],dependency=dep))
    indexed = indexed_replay(base,checked,test,inputs)
    templates = {t['id']:t for t in base['templates']}
    changed = []
    for t in checked['templates']:
        old = templates.pop(t['id'])
        if t['id'] in indexed:
            require(t==json.loads(json.dumps(indexed[t['id']])), 'indexed DAG differs from replay')
        excluded = ('operations','evidence')
        if t['id'] in indexed:
            excluded += ('execution','chunks')
        require({k:v for k,v in t.items() if k not in excluded} ==
                {k:v for k,v in old.items() if k not in excluded}, 'changed tiling or pipeline')
        if old['operations']==t['operations']:
            continue
        require(footprint(old)==footprint(t),'changed address footprint: '+t['id'])
        origin = t.get('copy',{}).get('origin',b['region_origins'].get(t['id']))
        evidence = b.get('sdk_refinements',{}).get(origin) or b['copy_calibration']['origins'].get(origin)
        require(evidence and (evidence.get('lines') or evidence.get('pasm_lines')),
                'changed operations without a reviewed PASM range')
        changed.append(dict(template=t['id'],origin=origin,lines=evidence.get('lines',evidence.get('pasm_lines')),
                            before=len(old['operations']),after=len(t['operations'])))
    require(not templates,'dropped templates')
    pending = ['dynamic path and repetitions', 'TSM destination and lifetime',
               'issue dependencies across origins', 'matching measured executable']
    if indexed:
        pending.append('Indexed payload and wait edges verified separately from index scratch. '
                       'Private index reloads, stores and their service time are not verified by this replay.')
    return dict(status='structural_checks_passed',changes=changed,additional_dependencies=added,
                work_delta={k:y.get(k,0)-x.get(k,0) for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k)},
                review_required=pending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('standard',type=Path,help='standard --emit-region output')
    parser.add_argument('assembly',type=Path)
    parser.add_argument('--bundle',type=Path,help='include an unsigned receipt skeleton from the sealed bundle')
    parser.add_argument('--checked',type=Path,help='PASM --emit-region output')
    parser.add_argument('--reports',type=Path,nargs=2,metavar=('STANDARD','PASM'))
    parser.add_argument('--receipt',type=Path)
    parser.add_argument('--inputs',type=Path,help='exact Tile inputs used for indexed PASM replay')
    parser.add_argument('--reverse', action='store_true', help='inventory PASM and unclaimed DSL work')
    parser.add_argument('--reverse-plan', type=Path, help='reviewed PASM coverage plan for checked or standard')
    parser.add_argument('--require-reverse-coverage', action='store_true',
                        help='write the audit, then exit 2 on incomplete coverage')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    if not (bool(args.checked)==bool(args.reports)==bool(args.receipt)):
        parser.error('provide --checked, --reports and --receipt together')
    try:
        base = load(args.standard)
        asm = data(args.assembly)
        report = inventory(base,asm)
        if args.bundle:
            from gtsim_tile_bundle import validate, select_kernel
            from gtsim_copy_waits import signature
            bundle = load(args.bundle)
            require(bundle['bundle_sha256']==report['bundle_sha256'],'wrong source bundle')
            sem,dev,_ = select_kernel(*validate(bundle),report['kernel'])
            provenance = bundle['provenance']
            report['receipt_draft'] = dict(schema='gtsim.copy-receipt.v1',
                bundle_sha256=report['bundle_sha256'],pasm_sha256=report['pasm_sha256'],
                tilelang=provenance['compiler_commit'],target=provenance['target'],
                sdk=None,options=dict(tilelang=provenance['pass_configs'],sdk=None),
                kernels={dev.kernel:dict(parameters=signature(sem),copies={},refinements={})})
        if args.checked:
            candidate = load(args.checked)
            meta = candidate['analysis']['copy_calibration']
            require(meta['pasm_sha256']==sha(asm) and meta['receipt_sha256']==sha(args.receipt.read_bytes()),
                    'different assembly or receipt')
            reports = list(map(load,args.reports))
            for dsl,r,path in zip((base,candidate),reports,(args.standard,args.checked)):
                require(r['status']=='validated' and r.get('emitted_region_sha256')==sha(path.read_bytes()),
                        'need the exact DSL from this validate-only report')
                require(r['analysis']['copy_calibration']==dsl['analysis']['copy_calibration'],
                        'report binding mismatch')
            report['comparison'] = compare(base,candidate,*reports,inputs=args.inputs)
            report['comparison']['hashes'] = {k:sha(data(p)) for k,p in
                [('standard',args.standard),('checked',args.checked),('receipt',args.receipt)]}
        if args.reverse or args.reverse_plan or args.require_reverse_coverage:
            from gtsim_sdk_reverse import audit
            target = args.checked or args.standard
            plan = load(args.reverse_plan) if args.reverse_plan else None
            report['reverse'] = audit(candidate if args.checked else base, asm, report,
                                      sha(data(target)), plan, sha(data(args.inputs)) if args.inputs else None)
            if args.reverse_plan:
                report['reverse']['plan_sha256'] = sha(data(args.reverse_plan))
        with args.out.open('x',encoding='utf8') as out:
            json.dump(report,out,ensure_ascii=False,indent=2)
            out.write('\n')
        if 'reverse' in report:
            print('Reverse coverage:', report['reverse']['status'], args.out)
            if args.require_reverse_coverage and report['reverse']['blockers']:
                parser.exit(2, 'Unresolved PASM coverage. See reverse.blockers in the audit.\n')
            return
        print('Reviewed structural delta' if args.checked else 'Static candidates only',args.out)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        parser.exit(1,f'SDK review failed: {exc}\n')


if __name__=='__main__':
    main()
