"""Reviewed PASM supplements. No name/shape-specific lowering or implicit timing fit."""

from collections import Counter, defaultdict
from math import prod
import re

from gtsim_region_model import require, integer
from gtsim_region_memory import union


def instructions(lines):
    for raw in lines:
        line = raw.partition(';')[0].strip()
        if line and not line.startswith('.') and not line.endswith(':'):
            yield line.split(None, 1)


def verify_indexed(lines, spec):
    """Verify a reviewed masked index->vector->TSM loop. Reject unproved overlap."""
    width = integer(spec['lane_bytes'], 'lane width', 1)
    slots = spec['warp_slots']
    rows = [i for w in slots for j in w for i in j]
    require(rows and all(0 < len(group) <= 32 for w in slots for group in w)
            and sorted(rows) == list(range(len(rows))), 'slot coverage is not a permutation')
    row_bytes = integer(spec['row_bytes'], 'row width', 1)
    require(row_bytes % width == 0 and len({len(w) for w in slots}) == 1, 'invalid gather geometry')
    rounds = len(slots[0]) * (row_bytes // width)
    count = 0
    pending, ready, reg = [], set(), None
    for inst in instructions(lines):
        op, args = inst[0], inst[1] if len(inst) > 1 else ''
        if op == 'vmem.ld.b32.ga.p':
            require('index' not in pending and 'index' not in ready, 'overlapping indexed address')
            pending.append('index')
        elif op == 's.wait':
            m = re.fullmatch(r'vldcnt\((\d+)\)', args)
            require(m and int(m[1]) < len(pending), 'unproved indexed wait')
            n = len(pending) - int(m[1])
            require(not int(m[1]) or spec.get('counter')=='ordered_vector_loads',
                    'nonzero indexed wait needs ordered retirement evidence')
            ready.update(pending[:n])
            del pending[:n]
        elif op.startswith(('vmem.ld.', 'tsm.st.')):
            match = re.fullmatch(r'(vmem\.ld|tsm\.st)\.b32(?:x(\d+))?(?:\.sign)?', op)
            require(match and width == 4 * int(match[2] or 1), 'indexed transfer width mismatch')
            operand = args.split(',')[0]
            if op.startswith('vmem.ld.'):
                require('index' in ready and reg is None, 'unverified indexed address wait')
                ready.remove('index')
                reg = operand
                pending.append('data')
            else:
                require('data' in ready and reg == operand, 'unverified indexed store')
                ready.remove('data')
                count += 1
                reg = None
        elif reg and op.startswith('v.'):
            from gtsim_copy_waits import operand_registers
            require(not operand_registers(reg).intersection(operand_registers(args.partition(',')[0])),
                    'indexed register clobber')
        else:
            require(not op.startswith(('vmem.', 'tsm.', 's.call')), 'unreviewed memory/control effect')
    require(not pending and not ready and not reg and count > 0 and count * integer(spec['loop_repeats'], 'loop repeats', 1) == rounds,
            'indexed dynamic loop count mismatch')
    if rounds != count:
        require(any(l.strip().startswith('s.cmp.') and l.partition(';')[0].strip().endswith(', '+hex(rounds))
                    for l in lines), 'missing loop bound evidence')
    return rounds


def conversion_window(part, spec):
    """One reviewed, branch-free TSM-to-TSM conversion sample per origin.

    A masked instruction consumes an issue slot, not necessarily useful work.
    This is a sensitivity estimate, never a proof of peak instruction rates.
    """
    from gtsim_region_schema import BITS
    seq = [i[0] for i in instructions(part)]
    require(len(seq) >= 3 and spec.get('path') == 'reviewed_issue_proxy',
            'explicit conversion issue review required')
    types = spec['dtypes']
    require(isinstance(types, list) and len(types) >= 2 and all(x in BITS for x in types),
            'invalid conversion types')
    n = integer(spec['elements_per_lane'], 'conversion elements per lane', 1)
    for op, direction, dtype in ((seq[0], 'ld', types[0]), (seq[-1], 'st', types[-1])):
        m = re.fullmatch(r'tsm\.' + direction + r'\.b(8|16|32|64)(?:x([1248]))?', op)
        require(m and int(m[1])*int(m[2] or 1) == n*BITS[dtype],
                'conversion TSM lane width mismatch')
    hist = Counter()
    for op in seq[1:-1]:
        if op in {'s.wait','s.nop','s.lop.emsk','s.xor.b32','s.or.b32','s.mov.b32',
                  's.and.b32','v.reg.dchk'}:
            continue
        require(re.fullmatch(r'v\.(?:shll|shrl|bfe|or|and|xor|lop3|mov|cmp|add|csel|cnvt|pcnvt)\.[a-z0-9.]+',op),
                'unsupported instruction or control flow in conversion window')
        hist[op] += 1
    require(dict(hist) == spec['histogram'] and any('.cnvt.' in k or '.pcnvt.' in k for k in hist),
            'conversion histogram mismatch')
    count = sum(hist.values())
    require(count > n*(len(types)-1), 'no additional issue work proven')
    return dict(spec, instructions_per_lane=count)


def add_conversion_work(t, spec):
    from gtsim_region_schema import BITS
    types = spec['dtypes']
    ops = t['operations']
    require(len(ops)==len(types)+1 and all(x['kind']=='port' and x['port']=='TSM'
            for x in (ops[0],ops[-1])), 'expected isolated TSM conversion chain')
    require(t.get('execution', 'dag') in ('stream','dag') and 'elements' in ops[1],
            'unsupported conversion execution geometry')
    size = ops[1]['elements']
    for i,(src,dst) in enumerate(zip(types,types[1:]),1):
        x = ops[i]
        require(x['kind']=='vector' and x['op']=='cast' and x['dtype']==src
                and x['output_dtype']==dst and x['elements']==size and x.get('replicas',1)==1
                and x.get('conversion_pack',1) in (0,1) and not x.get('rounding_groups')
                and x.get('grain_mode','logical')=='logical'
                and x['depends']==[ops[i-1]['id']], 'unverified conversion chain')
    require(ops[-1]['depends']==[ops[-2]['id']] and size%spec['elements_per_lane']==0
            and ops[0]['bytes']*8==size*BITS[types[0]] and ops[-1]['bytes']*8==size*BITS[types[-1]],
            'conversion chunk geometry mismatch')
    # Existing logical casts retain their own cost. Add only residual SIMD issue.
    extra = spec['instructions_per_lane']*(size//spec['elements_per_lane']) - size*(len(types)-1)
    name = ops[1]['id']+'_extra_issue'
    ops[1]['depends'] = [name]
    ops.insert(1,dict(id=name,kind='vector_issue',lane_ops=extra,depends=[ops[0]['id']]))
    return extra


def butterfly(part, operation):
    """Check the neutral seed and the actual XOR distance and RAW at each step."""
    r = operation.get('reduction') or {}
    op = {'Sum':'add','Max':'max'}.get(r.get('op'))
    require(op and r['offset']==0 and 0<r['stride']<r['span']<=32 and
            not any(n & (n-1) for n in (r['span'],r['stride'])), 'unsupported reduction')
    steps = (r['span']//r['stride']).bit_length()-1
    seq = [x for x in instructions(part) if x[0]!='s.nop']
    alu = 'v.'+op+'.f32'
    require(len(seq)==1+2*steps and seq[0][0]==alu and all(len(x)==2 for x in seq),
            'unexpected butterfly instruction sequence')
    args = [[s.strip().removesuffix('.reuse') for s in x[1].split(',')] for x in seq]
    require(len(args[0])==3 and args[0][2]==('0x0' if op=='add' else '0xff800000'),
            'missing neutral reduction seed')
    prev = args[0][0]
    for step in range(steps):
        i = 1+2*step
        shuffle, combine = args[i:i+2]
        require(seq[i][0]=='v.shuffle.bfly.b32' and len(shuffle)==4 and
                shuffle[1]==prev and shuffle[0]!=prev and int(shuffle[2],0)==r['span']>>(step+1)
                and int(shuffle[3],0)==0x3e0 and seq[i+1][0]==alu and len(combine)==3
                and combine[1:]==[prev,shuffle[0]], 'butterfly distance or RAW mismatch')
        prev = combine[0]
    return dict(op=op,steps=steps)


def lower_butterfly(t,spec):
    ops = t['operations']
    split = len(ops)-spec['steps']
    reductions, shuffles = ops[:split],ops[split:]
    require(t['execution']=='dag' and split>0 and
            all(x['kind']=='vector' and x['dtype']=='float32' for x in ops)
            and all(x['op']==spec['op'] and not x['depends'] for x in reductions)
            and all(x['op']=='shuffle_xor' and x['elements']==shuffles[0]['elements']
                    and x.get('replicas',1)==1 for x in shuffles)
            and shuffles[0]['depends']==[x['id'] for x in reductions]
            and all(b['depends']==[a['id']] for a,b in zip(shuffles,shuffles[1:])),
            'expected isolated warp reduction DAG')
    n = shuffles[0]['elements']
    useful = sum(x['elements'] for x in reductions)
    require(useful<=n, 'unsupported reduction work')
    alu = dict(kind='vector',dtype='float32',op=spec['op'],elements=n,semantic_op=spec['op'])
    result = [dict(alu,id='bf_seed',depends=[],semantic_elements=0)]
    for j,s in enumerate(shuffles):
        result.append(dict(s,depends=[result[-1]['id']]))
        result.append(dict(alu,id='bf_combine'+str(j),depends=[s['id']],
                           semantic_elements=useful if j+1==len(shuffles) else 0))
    t['operations'] = result


def verify_supplements(entry, lines, begin, end, implementation, intervals, device=None):
    """Bind supplemental slices to this kernel and the compiler's origin table."""
    plans = {}
    for origin, spec in entry.get('refinements', {}).items():
        operation = implementation['operations'].get(origin)
        require(operation and operation['device_nodes'] == spec['device_nodes'], 'wrong refinement origin')
        first, last = spec['lines']
        owned = [(first,last)]
        if spec['kind']=='fragment_reads':
            owned = [(r['load'],r['load']) for r in spec['loads']]
        require(begin < first <= last < end and all(hi<a or lo>b for lo,hi in owned for a,b in intervals),
                'overlap or out-of-kernel refinement')
        intervals.extend(owned)
        part = lines[first-1:last]
        kind = spec['kind']
        if kind == 'indexed':
            require('sync' in operation['copy_kinds'] and spec['lane_bytes'] * 8 in operation['vector_bits']
                    and len(spec['warp_slots']) * 32 <= implementation['threads'], 'indexed route/width mismatch')
            plans[origin] = dict(spec, rounds=verify_indexed(part, spec))
        elif kind == 'butterfly':
            plans[origin] = dict(spec, **butterfly(part,operation))
        elif kind == 'vector':
            ops = [i[0] for i in instructions(part)]
            require(ops == spec['opcodes'] and ops and spec['dtype'] == 'float32',
                    'vector instruction slice mismatch')
            mapping = {'v.rcp.f32':'rcp', 'v.mul.f32':'mul', 'v.add.f32':'add', 'v.exp2.f32':'exp2',
                       'v.max.f32':'max','v.min.f32':'min','v.shll.b32':'shift','v.fma.f32.rtn':'fma',
                       'v.sub.f32':'sub', 'v.fma.f32.rtte':'fma', 'v.fma.f32':'fma'}
            require(all(i in mapping for i in ops) and spec.get('path') == 'normal_serial',
                    'only reviewed straight-line normal vector paths supported')
            plans[origin] = dict(spec, expansion=[mapping[i] for i in ops])
        elif kind == 'fragment_reads':
            from gtsim_sdk_fragments import serial_loads, geometry
            require(device is not None and serial_loads(part, first)==spec['loads'],
                    'missing Device IR or fragment load sequence mismatch')
            plans[origin] = dict(spec, addresses=geometry(device, spec, implementation['threads']))
        elif kind == 'conversion_issue':
            plans[origin] = conversion_window(part, spec)
        elif kind == 'fence':
            require(any(i[0] in ('s.blksyn.defer','s.blksyn') for i in instructions(part))
                    and spec['after'] in implementation['operations'], 'missing block barrier evidence')
            plans[origin] = spec
        else:
            raise ValueError('unknown PASM refinement')
    return plans


def indexed_operations(template, spec, ids, base):
    """Reorder reads only after exact multiset verification. Keep mask/zero stores."""
    width, stride = spec['lane_bytes'], spec['row_bytes']
    ops = template['operations']
    reads = [o for o in ops if o['kind'] == 'memory']
    # Fully masked tiles can stay as a repeated stream of zero/select stores.
    # Explicit chunk_stream operations already describe all chunks. Never
    # collapse a repeated memory stream into a single indexed DAG.
    repeats = template['chunks'] if template.get('execution') == 'stream' else 1
    require(not reads or repeats == 1, 'indexed reads need explicit chunk addresses')
    require(repeats * sum(o['bytes'] for o in ops if o.get('port') == 'TSM') == len(ids)*stride,
            'indexed TSM footprint mismatch')
    valid = sum(0 <= i < spec['row_count'] for i in ids)
    if not reads:
        require(not valid, 'missing indexed loads')
        return 0
    source = reads[0]
    owners = defaultdict(list)
    for o in reads:
        require(o['access']=='read' and o['path']=='kvd' and o['allocation']==spec['allocation']
                and not o.get('depends') and not any(o.get('shift', [])) and o.get('repeat',1)==1,
                'expected independent concrete indexed reads')
        size = 0
        for lo,hi in o['ranges']:
            require(lo % width == hi % width == 0, 'unaligned indexed footprint')
            for pos in range(lo, hi, width):
                owners[pos].append(o['id'])
            size += hi-lo
        require(size == o['logical_bytes'], 'unproved indexed read multiplicity')
    remaining = Counter({pos:len(group) for pos,group in owners.items()})
    links = defaultdict(set)
    new = []
    for w, groups in enumerate(spec['warp_slots']):
        last = None
        for group in groups:
            for offset in range(0, stride, width):
                addrs = [base + ids[j]*stride + offset for j in group if 0 <= ids[j] < spec['row_count']]
                if not addrs:
                    continue
                key = 'indexed_' + str(len(new))
                for addr in addrs:
                    require(remaining[addr] > 0, 'indexed address outside reviewed multiset')
                    remaining[addr] -= 1
                    # Repeated addresses need not identify a unique consumer.
                    # Keep all possible producers for each such consumer.
                    for owner in owners[addr]:
                        links[owner].add(key)
                spans = union((a,a+width) for a in addrs)
                new.append(dict(source,id=key,depends=[last] if last else [],
                                ranges=spans,logical_bytes=len(addrs)*width))
                last = key
    require(not any(remaining.values()), 'incomplete indexed read coverage')
    for op in ops:
        if op['kind'] == 'memory':
            continue
        deps = sorted(set().union(*(links.get(x,{x}) for x in op.get('depends',[]))))
        new.append(dict(op,depends=deps))
    template.update(operations=new,execution='dag',chunks=1)
    return valid*stride


def refine(document, plans, inputs):
    """Apply reviewed normal paths only. Unmatched or stale receipts are errors."""
    if not plans:
        return
    origins = document['analysis']['region_origins']
    ts = {t['id']:t for t in document['templates']}
    counts = Counter()
    summary = {}
    xyz = document.get('launch_origin',[0,0,0])
    for phase in document['phases']:
        prior = defaultdict(list)
        for r in phase['regions']:
            origin = origins.get(r['id'])
            spec = plans.get(origin)
            if spec:
                t = ts[r['template']]
                kind = spec['kind']
                info = summary.setdefault(origin,dict(kind=kind, lines=spec['lines'], sites=0))
                info['sites'] += 1
                if kind == 'indexed':
                    require(prod(document['grid']) == phase['iterations'] == 1,
                            'indexed PASM needs specialized CTA and loop bounds')
                    def shift(field):
                        steps = spec[field]
                        require(len(steps)==3 and all(type(n) is int for n in steps),'invalid indexed strides')
                        return sum(x*y for x,y in zip(xyz,steps))
                    n = sum(len(group) for w in spec['warp_slots'] for group in w)
                    i = shift('index_strides') + n*counts[origin]
                    ids = inputs[spec['indices']][i:i+n]
                    require(i>=0 and len(ids)==n and all(type(v) is int for v in ids), 'missing index data')
                    size = indexed_operations(t, spec, ids, shift('source_strides'))
                    info['covered_bytes'] = info.get('covered_bytes',0) + size
                elif kind == 'fragment_reads':
                    from gtsim_sdk_fragments import lower
                    data = lower(t,spec)
                    info.update(per_tile=data, loads=spec['loads'])
                    info['tiles_per_cta'] = info.get('tiles_per_cta',0) + phase['iterations']
                elif kind == 'conversion_issue':
                    extra = add_conversion_work(t, spec)
                    info.update(status='diagnostic_issue_proxy', histogram=spec['histogram'])
                    info['extra_lane_ops_per_cta'] = info.get('extra_lane_ops_per_cta',0) + (
                        extra*t['chunks']*phase['iterations'])
                elif kind == 'butterfly':
                    lower_butterfly(t,spec)
                    info.update(steps=spec['steps'],op=spec['op'])
                elif kind == 'vector':
                    matches = [i for i,o in enumerate(t['operations']) if o.get('op') == spec['op']
                               and o['dtype'] == spec['dtype'] and o['kind']=='vector']
                    require(len(matches)==1, 'missing or ambiguous vector lowering')
                    index = matches[0]
                    old = t['operations'][index]
                    ds = old.get('depends',[])
                    seq = []
                    for j,op in enumerate(spec['expansion']):
                        name = old['id'] if j+1 == len(spec['expansion']) else old['id']+'_pasm'+str(j)
                        seq.append(dict(old, op=op, id=name, depends=ds,semantic_op=old['op'],
                                        semantic_elements=old['elements'] if not j else 0))
                        ds = [name]
                    t['operations'][index:index+1] = seq
                    info['ops'] = spec['expansion']
                else:
                    parents = prior[spec['after']]
                    require(parents, 'unproven cross-phase fence')
                    for parent in parents:
                        if not any(d['region']==parent['id'] and d['distance']==0 and d['lanes']=='all'
                                   for d in r['depends']):
                            r['depends'].append(dict(region=parent['id'],distance=0,lanes='all',
                                event='complete',view=ts[parent['template']]['view'],reason='reviewed PASM block fence'))
                counts[origin] += 1
            prior[origin].append(r)
    require(set(counts)==set(plans), 'unbound PASM refinement')
    document['analysis']['sdk_refinements'] = summary


def coverage(document):
    """Count unbound direct and compound global-to-TSM sites, not just known T.copy."""
    a = document['analysis']
    copies = a['copy_calibration']['origins']
    extra = a.get('sdk_refinements', {})
    missing = set()
    regions = defaultdict(list)
    for phase in document.get('phases', []):
        for region in phase['regions']:
            regions[region['template']].append(region)

    def read_only_tsm(r):
        def storage(name):
            v = document.get('views',{}).get(name,{})
            return document.get('allocations',{}).get(v.get('allocation'),{}).get('storage')
        outputs = [storage(k) for k in r.get('writes',[])]
        return (outputs and all(x in ('register','global') for x in outputs)
                and any(storage(k)=='tsm' for k in r.get('reads',[])))

    for t in document['templates']:
        ops = t['operations']
        if not (any(op.get('access') == 'read' for op in ops)
                and any(op.get('port') == 'TSM' for op in ops)):
            continue
        # Arithmetic can read both shared and global operands. Do not mistake
        # that shared source for a copy destination. Unknown views fail closed.
        if ('copy' not in t and regions[t['id']] and all(map(read_only_tsm,regions[t['id']]))
                and any(op['kind']=='vector' for op in ops)
                and all(not op.get('depends') for op in ops if op.get('port')=='TSM')):
            continue
        origin = t.get('copy', {}).get('origin', a.get('region_origins', {}).get(t['id'], t['id']))
        if extra.get(origin, {}).get('kind') == 'indexed':
            continue
        site = copies.get(origin, {})
        if not t.get('copy') or not site.get('path_verified') or site.get('reason'):
            missing.add(origin)
    a['sdk_uncovered_transfers'] = sorted(missing)


def check_coverage(analysis):
    status = analysis.get('copy_calibration', {})
    require(status.get('mode') == 'pasm', 'missing PASM binding')
    missing = set(analysis.get('sdk_uncovered_transfers', []))
    for origin, item in status.get('origins', {}).items():
        if not item.get('path_verified') or item.get('reason') or (
            item['kind']=='sync' and item['read_bytes'] != item['covered_bytes']
        ):
            missing.add(origin)
    require(not missing, 'incomplete PASM transfer coverage: ' + ', '.join(sorted(missing)))
