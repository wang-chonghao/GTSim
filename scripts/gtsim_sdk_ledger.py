"""Accounting primitives for reviewed, concrete PASM replays.

The reviewer supplies *machine* loop counts from compiled control flow. Counts
below are instruction visits, not measured active lanes or cycles. Divergent
paths must be separated by the caller before using a count as executed work.
"""
from collections import Counter, defaultdict
from math import prod
from gtsim_region_schema import require
from gtsim_region_memory import union
from gtsim_sdk_pairs import instructions


def visits(lines, first, last, loops):
    """Count selected function through exit, allowing nested but not crossing loops."""
    require(1 <= first <= last <= len(lines), 'invalid function interval')
    spans = []
    for start, end, trips in loops:
        require(first <= start < end <= last and type(trips) is int and trips > 0,
                'bad loop domain')
        for a,b in spans:
            require((a,b) != (start,end) and (end<a or b<start or
                    (a<=start and end<=b) or (start<=a and b<=end)), 'ambiguous loop intervals')
        spans.append((start,end))
    rows = []
    for n,op,args in instructions(lines,first,last):
        weight = prod(t for lo,hi,t in loops if lo<=n<=hi)
        rows.append((n,op,args,weight))
    return rows


def histogram(rows):
    hist = Counter()
    for _,op,_,weight in rows:
        hist[op] += weight
    return hist


def instances(doc):
    templates = {t['id']: t for t in doc['templates']}
    for phase in doc['phases']:
        for region in phase['regions']:
            t = templates[region['template']]
            weight = phase['iterations'] * doc['lanes']
            for field in ('operations','steady_operations','drain_operations'):
                for op in t.get(field,[]):
                    # chunk_stream is already an expanded list, like the runtime.
                    repeat = t['chunks'] if field=='operations' and t.get('execution')!='chunk_stream' else 1
                    yield region, op, weight * repeat


def ledger(doc, read_groups=None):
    """Per CTA before FU rounding. Lane counts and warp request bytes are distinct."""
    counts, accesses = Counter(), defaultdict(list)
    groups = read_groups or {}
    for region,op,n in instances(doc):
        kind = op['kind']
        if kind == 'vector':
            counts['lane:'+op['op']] += n*op['elements']*op.get('replicas',1)
        elif kind == 'vector_issue':
            counts['extra_issue_lanes'] += n*op['lane_ops']
        elif kind == 'cube':
            counts['cube_flop'] += n*2*prod(op['mnk'])
        elif kind == 'port':
            counts['port:'+op['port']] += n*op['bytes']
        elif kind == 'memory':
            name = region['id']
            scope = groups.get(name,name) if op['access']=='read' else name
            key = (scope,op['allocation'],op['access'],op['path'],tuple(op.get('shift',[0]*5)),n)
            accesses[key].extend(op['ranges'])
            counts['request:'+op['access']] += n*op.get('repeat',1)*sum(b-a for a,b in op['ranges'])
    return counts,{k:union(v) for k,v in accesses.items()}


def check_contract(before, after, joined_reads=()):
    """Same phase, same usage declarations or a superset, and no removed edge."""
    for key in set(before)|set(after):
        if key not in ('phases','templates','analysis'):
            require(before.get(key)==after.get(key),'launch or memory contract changed: '+key)
    require(len(before['phases'])==len(after['phases']), 'phase count changed')
    for p,q in zip(before['phases'],after['phases']):
        require(dict(p,regions=[])==dict(q,regions=[]) and len(p['regions'])==len(q['regions']),
                'changed loop geometry')
        for r,s in zip(p['regions'],q['regions']):
            require(dict(r,depends=[],reads=[])==dict(s,depends=[],reads=[]) and
                    all(e in s['depends'] for e in r['depends']) and set(r['reads'])<=set(s['reads']),
                    'lost region, read, write or dependence')
    # Default to per-region conservation. A proven adjacent, immutable
    # read pair may publish its data through a common warp-level DAG.
    groups = {}
    def written(d):
        return {op['allocation'] for _,op,_ in instances(d)
                if op['kind']=='memory' and op['access']!='read'}
    outputs = written(before) | written(after)
    for left,right in joined_reads:
        require(left != right and left not in groups and right not in groups,
                'overlapping read pairs')
        pairs = [(r,s) for phase in after['phases']
                 for r,s in zip(phase['regions'],phase['regions'][1:])
                 if (r['id'],s['id'])==(left,right)]
        require(len(pairs)==1 and any(e['region']==left and e['distance']==0
                and e['event']=='complete' for e in pairs[0][1]['depends']),
                'missing joined-read dependency')
        groups[right] = groups[left] = left
    if groups:
        for d in (before,after):
            for r,op,_ in instances(d):
                if r['id'] in groups and op['kind']=='memory':
                    require(op['access']=='read' and op['allocation'] not in outputs,
                            'joined reads must be immutable')
    a,x = ledger(before,groups)
    b,y = ledger(after,groups)
    require(x==y and all(a[k]==b[k] for k in ('cube_flop','port:MATRIX_TSM_READ','request:write')),
            'changed memory footprint, output traffic or matrix work')
    return dict(before=dict(a),after=dict(b),
                delta={k:b[k]-a[k] for k in sorted(a.keys()|b.keys()) if a[k]!=b[k]})
