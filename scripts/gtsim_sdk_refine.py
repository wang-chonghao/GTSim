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


def verify_supplements(entry, lines, begin, end, implementation, intervals):
    """Bind supplemental slices to this kernel and the compiler's origin table."""
    plans = {}
    for origin, spec in entry.get('refinements', {}).items():
        operation = implementation['operations'].get(origin)
        require(operation and operation['device_nodes'] == spec['device_nodes'], 'wrong refinement origin')
        first, last = spec['lines']
        require(begin < first <= last < end and all(last < a or first > b for a,b in intervals),
                'overlap or out-of-kernel refinement')
        intervals.append((first,last))
        part = lines[first-1:last]
        kind = spec['kind']
        if kind == 'indexed':
            require('sync' in operation['copy_kinds'] and spec['lane_bytes'] * 8 in operation['vector_bits']
                    and len(spec['warp_slots']) * 32 <= implementation['threads'], 'indexed route/width mismatch')
            plans[origin] = dict(spec, rounds=verify_indexed(part, spec))
        elif kind == 'vector':
            ops = [i[0] for i in instructions(part)]
            require(ops == spec['opcodes'] and ops and spec['dtype'] == 'float32',
                    'vector instruction slice mismatch')
            mapping = {'v.rcp.f32':'rcp', 'v.mul.f32':'mul', 'v.add.f32':'add', 'v.exp2.f32':'exp2',
                       'v.sub.f32':'sub', 'v.fma.f32.rtte':'fma', 'v.fma.f32':'fma'}
            require(all(i in mapping for i in ops) and spec.get('path') == 'normal_serial',
                    'only reviewed straight-line normal vector paths supported')
            plans[origin] = dict(spec, expansion=[mapping[i] for i in ops])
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
    require(sum(o['bytes'] for o in ops if o.get('port') == 'TSM') == len(ids)*stride,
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
                        seq.append(dict(old, op=op, id=name, depends=ds))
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
    for t in document['templates']:
        ops = t['operations']
        if not (any(op.get('access') == 'read' for op in ops)
                and any(op.get('port') == 'TSM' for op in ops)):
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
