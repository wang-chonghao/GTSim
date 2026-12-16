"""Check sealed model evidence and rebuild a reviewed alternative without measured times."""
import argparse
import copy
import json
import sys
from pathlib import Path
from hashlib import sha256

here=Path(__file__).resolve().parent
if (here/'scripts').is_dir():
    sys.path.insert(0,str(here/'scripts'))
elif len(here.parents)>=4:
    sys.path.insert(0,str(here.parents[3]/'scripts'))
from gtsim_region_schema import require
from gtsim_sdk_review import compare,load,sha,data
from gtsim_sdk_ledger import ledger
from mask_chain import with_dependencies
import fp8_review
import quant_review


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify_parent(root):
    baseline,selected=(load(root/(s+'.json')) for s in ('v0','v1'))
    reports=[load(root/(s+'.check.json')) for s in ('v0','v1')]
    for tag,doc,report in zip(['v0','v1'],[baseline,selected],reports):
        require(report['status']=='validated' and
                report['emitted_region_sha256']==digest(root/(tag+'.json')) and
                report['analysis']['copy_calibration']==doc['analysis']['copy_calibration'],
                'stale parent validation')
    a=selected['analysis']['copy_calibration']
    asm=data(root/'kernel.s')
    require(a['pasm_sha256']==sha(asm) and a['receipt_sha256']==digest(root/'receipt.json'),
            'assembly or receipt mismatch')
    require(reports[0]['input_sha256']==digest(root/'bundle.json.gz') and
            reports[0]['inputs_sha256']==digest(root/'tile_inputs.json'),'input mismatch')
    result=compare(baseline,selected,*reports,inputs=root/'tile_inputs.json')
    require(result['status']=='structural_checks_passed','structural audit failed')
    return selected,asm.decode().splitlines(),result


def verify(root):
    meta=load(root/'review.json')
    for name,value in meta['files'].items():
        require(Path(name).name==name and digest(root/name)==value,'unbound artifact '+name)
    src,lines,comparison=verify_parent(root)
    kind=meta['kind']
    if kind=='fp4':
        from strict_cases import expert
        from gtsim_sdk_ledger import check_contract
        from gtsim_sdk_pairs import instructions
        doc=copy.deepcopy(src)
        c=src['analysis']['copy_calibration']
        first,=[n for n,l in enumerate(lines,1) if l.strip().startswith(c['kernel']+':')]
        end=next(n for n,x,y in instructions(lines,first,len(lines)) if x=='simt.exit')
        spec=load(root/'receipt.json')['kernels'][c['kernel']]['refinements']
        review=expert(doc,lines,first,end,spec)
        joined=[(r['id'],s['id']) for p in doc['phases'] for r,s in zip(p['regions'],p['regions'][1:])
                if any(e['reason'].startswith('joined per-warp') for e in s['depends'])]
        review.update(check_contract(src,doc,joined))
    elif kind=='fp8':
        doc,review=fp8_review.review(src,lines,(root/'input.hg').read_text(encoding='utf8'))
    elif kind=='quant':
        doc,review=quant_review.lower(src,lines)
    elif kind=='indexed':
        require(src['analysis'].get('sdk_refinements') and
                any(x.get('kind')=='indexed' for x in src['analysis']['sdk_refinements'].values()),
                'missing indexed review')
        doc=src
        review=dict(before=dict(ledger(load(root/'v0.json'))[0]),after=dict(ledger(doc)[0]))
        require(review['before']==review['after'],'indexed work mismatch')
    else:
        raise ValueError('unrecognized review family')
    if meta['mask_path']:
        require(kind in ('fp8','fp4'),'unexpected mask policy')
        doc=with_dependencies(doc,lines)
    payload=(root/'v1.json').read_bytes() if kind=='indexed' else (
        json.dumps(doc,ensure_ascii=False,indent=2)+'\n').encode()
    if sha(payload)!=meta['dsl_sha256'] and kind!='indexed':
        payload=payload.replace(b'\n',b'\r\n')
    require(sha(payload)==meta['dsl_sha256'],'reconstruction mismatch')
    return payload,dict(parent=digest(root/'v1.json'),kind=kind,mask_path=meta['mask_path'],
                    comparison=comparison,review=review,
                    scope='reviewed alternative. No dynamic instruction or real binary identity proof')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('evidence',type=Path)
    p.add_argument('output',type=Path,help='new output directory')
    args=p.parse_args()
    payload,report=verify(args.evidence)
    args.output.mkdir(exist_ok=False)
    target=args.output/'reviewed.json'
    target.write_bytes(payload)
    report['sha256']=digest(target)
    (args.output/'reviewed.audit.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(report['sha256'],target)


if __name__=='__main__':
    main()
