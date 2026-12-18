"""Independent PASM -> concrete Tile work audit. No simulator or timing inputs.

An agent supplies reviewed machine trip counts, masks and semantic joins. The
checker owns instruction enumeration, width arithmetic, DSL totals and edges.
All dynamic work is for one representative CTA, before cache coalescing.
"""
from collections import Counter, defaultdict
from math import prod
import re

from gtsim_region_schema import require
from gtsim_sdk_ledger import instances, visits


SCHEMA = 'gtsim.reverse.v1'
BLOCKERS = ('Unmapped', 'Mismatch', 'Uncertain')
CONTROL = ('s.cbr', 'simt.rcbr', 'simt.exit', 's.savepc', 's.nop', 'v.reg.dchk', 'v.tid.init')
SCALAR = {'mov', 'or', 'xor', 'and', 'lop', 'shrl', 'shll', 'add', 'sub', 'mul', 'mull',
          'mulw', 'mulh', 'lop3', 'not', 'cmp', 'cnvt', 'read_hwreg', 'csel', 'min', 'max', 'bfe'}
VECTOR = {'mov', 'fma', 'mulw', 'ucmp', 'madl', 'madw', 'mul', 'add', 'sub', 'or', 'xor', 'and', 'lop3',
          'shll', 'shrl', 'pcnvt', 'cnvt', 'max', 'min', 'csel', 'cmp', 'bfe', 'abs', 'div'}
SFU = {'exp', 'exp2', 'rcp', 'rsqrt', 'sqrt', 'log', 'log2', 'sin', 'cos', 'tanh'}


def classify(op, args):
    if op.startswith('vmem.aiu.ld.tsm.'):
        return 'AIU'
    if op.startswith('vmem.ld.tsm.'):
        return 'Async'
    if op.startswith(('vmem.ld.', 'vmem.st.')):
        space = 'PrivateCandidate' if op.endswith('.ga.p') or '%tid' in args else 'GM'
        return space + ('.read' if op.startswith('vmem.ld.') else '.write')
    if op.startswith(('tsm.ld.', 'tsm.st.')):
        return 'TSM.read' if op.startswith('tsm.ld.') else 'TSM.write'
    if op.startswith('smem.ld.'):
        return 'ScalarMemory.read'
    if op.startswith(('v.mma.', 'v.mm.')):
        return 'MMA'
    if op.startswith('v.shuffle.'):
        return 'SHFL'
    if op == 's.wait' or op.startswith('s.wait.'):
        return 'Wait'
    if op == 'vmem.acp.commit.grp':
        return 'Barrier'
    if op.startswith(('s.blksyn.', 'vmem.fence.')) or op == 's.blksyn':
        return 'Barrier'
    if any(op == k or op.startswith(k + '.') for k in CONTROL):
        return 'Control'
    unit, _, rest = op.partition('.')
    name = rest.partition('.')[0]
    if unit == 's' and name in SCALAR:
        return 'Scalar'
    if unit == 'v' and name in SFU:
        return 'SFU'
    if unit == 'v' and name in VECTOR:
        return 'VALU'
    return 'Unknown'


def work(op):
    """Comparable DSL work. Bytes are executed requests, not distinct addresses."""
    kind = op['kind']
    if kind == 'memory':
        key = ':'.join([kind, op['allocation'], op['access'], op['path']])
        return key, op.get('repeat', 1) * sum(b-a for a, b in op['ranges'])
    if kind == 'port':
        return 'port:' + op['port'], op['bytes']
    if kind == 'cube':
        return 'cube:' + op['dtype'], 2 * prod(op['mnk'])
    if kind == 'vector':
        return 'vector:' + op['op'] + ':' + op['dtype'], op['elements'] * op.get('replicas', 1)
    if kind == 'copy_command':
        return kind, op['commands']
    if kind == 'vector_issue':
        return kind, op['lane_ops']
    if kind == 'delay' and not op['cycles']:
        return None, 0
    return 'unsupported:' + kind, 1


def index_dsl(doc):
    buckets = defaultdict(list)
    totals = Counter()
    for region, op, weight in instances(doc):
        key, value = work(op)
        if key and value:
            buckets[key].append((region, op, weight, weight * value))
            totals[key] += weight * value
    return buckets, totals


def select(selector, buckets, owned):
    require(set(selector) <= {'key', 'regions', 'templates', 'ids'}, 'unknown DSL filter')
    key = selector['key']
    for name in ('regions', 'templates', 'ids'):
        if name in selector:
            require(isinstance(selector[name], list) and selector[name], 'empty or invalid DSL filter')
    rows = []
    for record in buckets.get(key, ()):
        region, op, _, _ = record
        if any(field in selector and value not in selector[field] for field, value in
               [('regions', region['id']), ('templates', region['template']), ('ids', op['id'])]):
            continue
        token = (id(region), id(op))
        require(token not in owned, 'DSL operation claimed twice: ' + region['id'] + '/' + op['id'])
        owned.add(token)
        rows.append(record)
    return rows


def natural(n):
    return type(n) is int and n >= 0


def activity(group, trips, warps):
    """Histogram includes disabled warps so the loop domain can be checked."""
    if 'lanes' in group:
        require('mask_histogram' not in group and len(group['lanes']) == warps, 'need one mask count per warp')
        hist = [(lanes, trips) for lanes in group['lanes']]
    elif 'mask_histogram' in group:
        hist = group['mask_histogram']
    else:
        return None
    require(all(natural(a) and a <= 32 and natural(n) for a, n in hist) and
            sum(n for a, n in hist) == trips * warps, 'warp visits disagree with machine loop domain')
    return sum(n for a, n in hist if a), sum(a*n for a, n in hist)


def units(kind, op, group, active):
    """Return work per static site including all machine visits, or unknown."""
    if active is None:
        return None
    warps, lanes = active
    if kind == 'MMA':
        shape = re.search(r'\.m(\d+)n(\d+)k(\d+)(?:\.|$)', op)
        if not shape or lanes != 32 * warps:
            return None
        return 2 * prod(map(int, shape.groups())) * warps
    if kind == 'AIU':
        # Descriptor dimensions cannot be recovered from .bNN alone.
        size = group.get('bytes_per_issue')
        return warps * size if natural(size) and size else None
    if kind in ('VALU', 'SFU', 'SHFL'):
        width = re.search(r'\.[bifu]\d+x(\d+)(?:\.|$)', op)
        return lanes * (int(width[1]) if width else 1)
    width = re.search(r'\.b(8|16|32|64|128)(?:x(\d+))?(?:\.|$)', op)
    if width:
        return lanes * (int(width[1]) // 8) * int(width[2] or 1)
    return None


def compatible(kind, key, op):
    if kind in ('AIU', 'Async'):
        return key.startswith('memory:') and key.endswith(':read:l2')
    if kind.startswith(('GM.', 'PrivateCandidate.')):
        return key.startswith('memory:') and key.endswith(':' + kind.split('.')[1] + ':kvd')
    if kind.startswith('TSM.'):
        return key == 'port:TSM' or (kind == 'TSM.read' and key == 'port:MATRIX_TSM_READ')
    if kind == 'MMA':
        dtype = next((d for token, d in (('.bf16.', 'bfloat16'), ('.f16.', 'float16'),
                                        ('.f8.e4m3.e4m3.', 'float8_e4m3'),
                                        ('.tf32.', 'custom[tfloat32]')) if token in op), None)
        return key.startswith('cube:') and (not dtype or key == 'cube:' + dtype)
    if kind in ('VALU', 'SFU', 'SHFL'):
        if key == 'vector_issue':
            return kind == 'VALU'
        if not key.startswith('vector:'):
            return False
        _, name, dtype = key.split(':')
        if any('.' + code in op and dtype != expected for code, expected in
               [('f32', 'float32'), ('f16', 'float16'), ('bf16', 'bfloat16'), ('f64', 'float64')]) and (
                not op.startswith(('v.cnvt.', 'v.pcnvt.', 'v.cmp.'))):
            return False
        if kind == 'SHFL':
            return name.startswith(('shfl', 'shuffle'))
        if kind == 'SFU':
            return name in SFU
        if name in SFU or name.startswith(('shfl', 'shuffle')):
            return False
        code = op.split('.')[1]
        if code in ('cnvt', 'pcnvt'):
            return name.startswith('cast')
        return name == code or (code == 'mov' and name in ('fill', 'copy', 'move')) or (
            code == 'cmp' and name == 'compare') or (code == 'csel' and name == 'select')
    return False


def pair_edges(edge, sources, targets):
    """Pair in operation order within the same region instance, never across CTAs."""
    queues = defaultdict(list)
    for region, op, weight, _ in sources:
        queues[id(region)].append((op['id'], weight))
    pos = Counter()
    missing = 0
    examples = []
    for region, op, weight, _ in targets:
        k = id(region)
        i = pos[k]
        pos[k] += 1
        expected = queues[k][i] if i < len(queues[k]) else None
        if not expected or expected[1] != weight or expected[0] not in op.get('depends', []):
            missing += weight
            if len(examples) < 5:
                examples.append([region['id'], expected[0] if expected else None, op['id']])
    surplus = sum(weight for k, q in queues.items() for _, weight in q[pos[k]:])
    return dict(edge=edge, missing=missing, unmatched_producers=surplus, examples=examples,
                status='Mapped' if targets and not missing and not surplus else 'Mismatch')


def region_edges(edge, sources, targets, phases):
    """Direct, same-phase completion only. An issue edge cannot release data."""
    producers = {(phases[id(r)], r['id']) for r, _, _, _ in sources}
    consumers = {id(r): r for r, _, _, _ in targets}
    used = set()
    missing = []
    for token, region in consumers.items():
        hits = {(phases[token], dep['region']) for dep in region['depends']
                if dep.get('distance') == 0 and dep.get('event') == 'complete'
                and dep.get('lanes') in ('same', 'all')} & producers
        if not hits:
            missing.append(region['id'])
        used.update(hits)
    return dict(edge=edge, missing=len(missing), unmatched_producers=len(producers-used),
                examples=missing[:5], status='Mapped' if consumers and not missing and
                used == producers else 'Mismatch')


def missing_loops(lines, first, last, rows, loops):
    """Catch undeclared direct machine backedges. Do not treat post-exit traps as loops."""
    labels = {}
    for n in range(first, last + 1):
        label = lines[n-1].partition(';')[0].strip()
        if label.endswith(':'):
            labels[label[:-1]] = n
    end = max((n for n, op, _a, _t in rows if op == 'simt.exit'), default=last)
    known = {(a, b) for a, b, _ in loops}
    missing = []
    for n, op, args, _ in rows:
        if n > end or not op.startswith(('s.cbr', 'simt.rcbr')):
            continue
        target = labels.get(args.split(',')[-1].strip())
        if target and target < n and (target, n) not in known:
            missing.append([target, n])
    return missing


def audit(doc, asm, inventory, dsl_sha256, plan=None, inputs_sha256=None):
    """Return partial evidence even for an incomplete plan. Invalid bindings are fatal."""
    identity = {k: inventory[k] for k in ('kernel', 'pasm_sha256', 'bundle_sha256')}
    identity.update(dsl_sha256=dsl_sha256, inputs_sha256=inputs_sha256)
    meta = doc['analysis']['copy_calibration']
    require(all(meta[k] == identity[k] for k in ('kernel', 'bundle_sha256')) and
            (not meta.get('pasm_sha256') or meta['pasm_sha256'] == identity['pasm_sha256']),
            'different kernel, bundle or PASM')
    draft = dict(schema=SCHEMA, identity=identity, loops=[], control_review='', groups=[], edges=[])
    if plan is None:
        plan = draft
    require(set(plan) == set(draft) and plan['schema'] == SCHEMA and plan['identity'] == identity,
            'wrong reverse schema, fields or artifact identity')
    lines = asm.decode().splitlines()
    first, last = inventory['lines']
    family = doc.get('schema') == 'gtsim.region.family.v1'
    if family:
        require(not plan['groups'] and not plan['edges'], 'review mappings on concrete CTA variants')
    else:
        require(type(doc['cta']['warps']) is int and doc['cta']['warps'] > 0, 'invalid CTA')
    require(all(natural(a) and natural(b) for a, b, _ in plan['loops']), 'bad loop endpoints')
    rows = visits(lines, first, last, plan['loops'])
    require(rows, 'no PASM instructions in selected kernel')
    buckets, totals = ({}, Counter()) if family else index_dsl(doc)
    warps = None if family else doc['cta']['warps']
    by_op = defaultdict(list)
    for n, op, args, count in rows:
        by_op[op].append((n, classify(op, args), count))
    covered, owned, joined = set(), set(), {}
    mapped = Counter()
    results = []
    sync = {}
    for g in plan['groups']:
        require(isinstance(g, dict), 'invalid group')
        require(set(g) <= {'id', 'opcode', 'lines', 'sites', 'reason', 'ignore', 'lanes',
                           'mask_histogram', 'bytes_per_issue', 'target', 'destination', 'command', 'edges'},
                'unknown reverse group field')
        name, opcode = g['id'], g['opcode']
        require(isinstance(name, str) and name and name not in joined, 'invalid or duplicate group')
        require(isinstance(g['reason'], str) and g['reason'].strip(), 'missing evidence for ' + name)
        require(('sites' in g) != ('lines' in g), 'specify sites or lines')
        if 'sites' in g:
            require(all(natural(n) for n in g['sites']), 'bad PASM line number')
            sites = set(g['sites'])
            selected = [r for r in by_op[opcode] if r[0] in sites]
            require(len(selected) == len(g['sites']) == len(sites), 'bad PASM sites: ' + name)
        else:
            lo, hi = g['lines']
            require(natural(lo) and natural(hi) and first <= lo <= hi <= last, 'outside selected PASM kernel')
            selected = [r for r in by_op[opcode] if lo <= r[0] <= hi]
        require(selected and len({(k, t) for _, k, t in selected}) == 1,
                'split empty or mixed route/trip group: ' + name)
        numbers = [n for n, _, _ in selected]
        require(not covered.intersection(numbers), 'PASM instruction claimed twice')
        covered.update(numbers)
        _, kind, trips = selected[0]
        joined[name] = []
        result = dict(id=name, opcode=opcode, family=kind, sites=numbers, reason=g['reason'],
                      static=len(numbers), machine_visits=trips*len(numbers), status='Uncertain')
        results.append(result)
        require(type(g.get('ignore', False)) is bool, 'ignore must be boolean')
        require('bytes_per_issue' not in g or kind == 'AIU', 'only AIU needs descriptor bytes')
        if g.get('ignore'):
            require(kind in ('Scalar', 'Control') and set(g).isdisjoint({'target', 'destination', 'command', 'edges'}),
                    'cannot ignore workload, wait or unknown opcode')
            result['status'] = 'Ignored'
            continue
        if kind in ('Wait', 'Barrier'):
            require(set(g).isdisjoint({'target', 'destination', 'command'}), 'sync requires dependency evidence')
            sync[name] = g.get('edges', [])
            continue
        require('edges' not in g, 'only synchronization groups reference edges')
        if kind in ('Unknown', 'Scalar', 'Control'):
            continue
        active = activity(g, trips, warps)
        amount = units(kind, opcode, g, active)
        if active is not None:
            result.update(warp_issues=active[0]*len(numbers), active_lanes=active[1]*len(numbers))
        if amount is None:
            continue
        expected = len(numbers) * amount
        result['pasm_work'] = expected
        if 'target' not in g:
            result['status'] = 'Ignored' if expected == 0 else 'Unmapped'
            continue
        is_copy = kind in ('AIU', 'Async')
        require(is_copy or set(g).isdisjoint({'destination', 'command'}), 'unexpected copy targets')
        status = 'Mapped' if len(numbers) == 1 else 'Aggregated'
        endpoints = {}
        for field in (('target', 'destination', 'command') if is_copy else ('target',)):
            if field not in g:
                status = 'Mismatch'
                continue
            selector = g[field]
            key = selector['key']
            matches = select(selector, buckets, owned)
            actual = sum(row[-1] for row in matches)
            mapped[key] += actual
            if field == 'target':
                joined[name] = matches
            endpoints[field] = matches
            route_ok = compatible(kind, key, opcode) if field == 'target' else (
                key == 'port:TSM' if field == 'destination' else key == 'copy_command')
            if field == 'command':
                expected = result['warp_issues']
            result[field] = dict(selector=selector, dsl_work=actual, delta=actual-expected,
                                 operations=len(matches), compatible=route_ok)
            if not route_ok or actual != expected or not matches:
                status = 'Mismatch'
            elif len(matches) > 1 and status == 'Mapped':
                status = 'Aggregated'
        if is_copy and len(endpoints) == 3:
            result['copy_edges'] = [pair_edges([a, b], endpoints[a], endpoints[b])
                                    for a, b in [('command', 'target'), ('target', 'destination')]]
            if any(e['status'] != 'Mapped' for e in result['copy_edges']):
                status = 'Mismatch'
        result['status'] = status

    edges = {}
    phases = {id(r): i for i, phase in enumerate(doc.get('phases', [])) for r in phase['regions']}
    for edge in plan['edges']:
        require(set(edge) - {'scope'} == {'id', 'from', 'to', 'reason'} and edge['reason'].strip() and
                edge.get('scope', 'operation') in ('operation', 'region') and
                edge['id'] not in edges and edge['from'] != edge['to'], 'invalid edge declaration')
        src, dst = joined[edge['from']], joined[edge['to']]
        edges[edge['id']] = (region_edges(edge, src, dst, phases) if edge.get('scope') == 'region'
                             else pair_edges(edge, src, dst))
    for result in results:
        if result['id'] in sync:
            refs = sync[result['id']]
            result['edges'] = refs
            if refs:
                result['status'] = ('Mapped' if all(edges[e]['status'] == 'Mapped' for e in refs)
                                    else 'Mismatch')

    for opcode, candidates in by_op.items():
        gaps = defaultdict(list)
        for n, kind, trips in candidates:
            if n not in covered:
                gaps[kind, trips].append(n)
        for (kind, trips), numbers in gaps.items():
            unresolved = kind in ('Unknown', 'Wait', 'Barrier', 'Control', 'Scalar')
            results.append(dict(opcode=opcode, family=kind, sites=numbers, static=len(numbers),
                                machine_visits=len(numbers)*trips,
                                status='Uncertain' if unresolved else 'Unmapped'))
    counts = Counter()
    for result in results:
        counts[result['status']] += result['static']
    require(sum(counts.values()) == len(rows), 'incomplete instruction partition')
    remainder = dict(totals - mapped)
    blockers = [s for s in BLOCKERS if counts[s]]
    if family:
        blockers.append('needs_concrete_cta_variants')
    missing = missing_loops(lines, first, last, rows, plan['loops'])
    if missing:
        blockers.append('undeclared_machine_loops')
    if last < len(lines) and not lines[last].strip().startswith('.'):
        blockers.append('ambiguous_function_boundary')
    if any(re.match(r'^\s*\S+:\s*\S', line.partition(';')[0]) for line in lines[first-1:last]):
        blockers.append('inline_label_requires_review')
    # A private reload that is never linked to a consumer cannot prove alignment.
    producers = {e['from'] for e in plan['edges']}
    unlinked = [r['id'] for r in results if r['family'] == 'PrivateCandidate.read' and
                r.get('pasm_work') and r['id'] not in producers]
    if unlinked:
        blockers.append('missing_private_consumer_review')
    if remainder:
        blockers.append('unclaimed_dsl_work')
    if any(r['status'] != 'Mapped' for r in edges.values()):
        blockers.append('dependency_mismatch')
    if not isinstance(plan['control_review'], str) or not plan['control_review'].strip():
        blockers.append('missing_control_review')
    if any(v.get('kind') == 'indexed' for v in (meta.get('refinements') or {}).values()) and not inputs_sha256:
        blockers.append('missing_indexed_inputs')
    return dict(plan_draft=draft, status='blocked' if blockers else 'coverage_passed',
                scope='Reviewer-supplied control flow and masks, per CTA. Only declared edges verified.',
                control_review=plan['control_review'], loops=plan['loops'], blockers=blockers,
                undeclared_backedges=missing,
                static_instructions=len(rows), static_by_status=dict(counts), groups=results,
                unlinked_private_reads=unlinked, edges=list(edges.values()), dsl_work=dict(totals), unclaimed_dsl_work=remainder)
