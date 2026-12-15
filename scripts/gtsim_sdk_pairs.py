"""Match one vector load to one shared store through interleaved PASM.

Only the endpoints are owned by an origin. A common wait can serve several
loads. Do not infer independence across origins or move any external edge.
"""
from collections import Counter
import re

from gtsim_region_schema import require
from gtsim_copy_waits import LOAD, STORE, operand_registers, registers


def instructions(lines, start, end):
    for n in range(start, end + 1):
        text = lines[n-1].partition(';')[0].strip()
        if not text or text.startswith('.') or text.endswith(':'):
            continue
        op, *args = text.split(None, 1)
        yield n, op, args[0] if args else ''


def width(match):
    return int(match[1]) * int(match[2] or 1) // 8


def endpoint(op, args, pattern):
    match = pattern.fullmatch(op)
    reg, sep, addr = args.partition(',')
    require(match and sep and '[' in addr and ']' in addr,
            'unverified vector memory operand')
    require(len(registers(reg)) == (width(match)+3)//4, 'invalid pair data width')
    return reg, addr.strip(), width(match)


def scan(lines, first, last):
    """Static candidates only. No loop trip count or memory layout inference."""
    live, pairs, rejected = {}, [], []
    hist = Counter()
    for n, op, args in instructions(lines, first, last):
        hist[op] += 1
        words = operand_registers(args)
        count = re.fullmatch(r'vldcnt\((\d+)\)', args) if op == 's.wait' else None
        # Fail closed on changes of control, unclassified side effects, or use
        # (including address use and clobber) of a live payload before its store.
        for ld, item in list(live.items()):
            error = None
            if STORE.fullmatch(op) and args.partition(',')[0] == item['register']:
                reg, addr, size = endpoint(op,args,STORE)
                if not item.get('wait') or size != item['lane_bytes'] or item['words'] & operand_registers(addr):
                    error = 'missing wait or store width/address mismatch'
                else:
                    pairs.append(dict(load=ld,store=n,store_address=addr,
                                      **{k:v for k,v in item.items() if k not in ('words','younger')}))
                    del live[ld]
                    continue
            elif words & item['words']:
                error = 'intermediate register use or clobber'
            elif LOAD.fullmatch(op):
                item['younger'] += 1
            elif count:
                if 'wait' not in item and item['younger'] >= int(count[1]):
                    item.update(wait=n, threshold=int(count[1]))
            elif op == 's.wait':
                if not re.fullmatch(r'(tsmcnt|commit_group)\(\d+\)|vmem_fence_blk', args):
                    error = 'unsupported wait'
            elif not (STORE.fullmatch(op) or op in ('s.blksyn.defer','s.nop','vmem.fence.blk',
                         'vmem.acp.commit.grp','s.mulh.u32','s.csel.b32','s.not.b32') or re.fullmatch(
                         r'(?:[sv]\.(?:mov|add|mul|mull|mulw|madw|madl|and|or|xor|lop3|shll|shrl|bfe|'
                         r'cnvt|pcnvt|cmp|fma|mm|reg\.dchk)|tsm\.ld\.mat)(?:\.[a-z0-9]+)*',op)):
                error = 'unverified control flow or instruction'
            if error:
                rejected.append(dict(load=ld, line=n, reason=error))
                del live[ld]
        if LOAD.fullmatch(op):
            try:
                reg, addr, size = endpoint(op,args,LOAD)
            except ValueError as exc:
                rejected.append(dict(load=n,line=n,reason=str(exc)))
                continue
            live[n] = dict(register=reg, words=operand_registers(reg), load_address=addr,
                           lane_bytes=size, younger=0)
    rejected.extend(dict(load=n,line=last,reason='unconsumed') for n in live)
    return dict(pairs=pairs,other_loads=rejected,static_opcodes=dict(hist))


def payload_lines(spec):
    """Disjoint ownership includes every payload, but not shared wait instructions."""
    require(not ('pair' in spec and 'pairs' in spec), 'ambiguous copy evidence')
    pairs = spec.get('pairs', [spec.get('pair')])
    require(isinstance(pairs,list) and pairs and all(isinstance(p,dict) for p in pairs),
            'missing PASM pair list')
    flat = [p.get(field) for p in pairs for field in ('load','store')]
    require(all(type(n) is int for n in flat) and len(set(flat))==len(flat),
            'invalid or duplicate payload line')
    require(spec['lines']==[min(flat),max(flat)],'pair envelope mismatch')
    return [(n,n) for n in flat]


def paired(lines, spec, begin, end):
    """Pairs in Device TIR round order. Issue and store order come from PASM."""
    payload_lines(spec)
    first,last = spec['lines']
    pairs = spec['pairs'] if 'pairs' in spec else [spec['pair']]
    require(begin < first < last < end and spec['kind']=='sync' and len(pairs)==spec['rounds'],
            'expected one load/store pair per round')
    found = {p['load']:p for p in scan(lines,first,last)['pairs']}
    require(all(found.get(p['load'])==p for p in pairs),'PASM pair differs from reviewed operands or wait')
    require(all(p['lane_bytes']==spec['lane_bytes'] for p in pairs) and
            spec['load_addresses']==[p['load_address'] for p in pairs], 'pair width or source mismatch')
    require(not any(p['threshold'] for p in pairs) or spec.get('counter')=='ordered_vector_loads',
            'unproved nonzero counter semantics')
    if 'active_threads' in spec:
        require(len(pairs)==1,'unsupported multi-round prefix mask')
        verify_guard(lines, spec, begin, end)
    ordered = sorted(enumerate(pairs),key=lambda x:x[1]['load'])
    if len(pairs)>1:
        # A deferred barrier inside *every* live interval does not
        # separate the rounds. Keep the original external region fences.
        lo = max(p['load'] for p in pairs)
        hi = min(p['store'] for p in pairs)
        require(not any(op.startswith(('s.cbr','simt.','s.lop.emsk','s.savepc','s.br')) or
                        (op.startswith('s.blksyn') and not (op=='s.blksyn.defer' and lo<n<hi))
                        for n,op,_ in instructions(lines,first,last)),
                'control or barrier crosses copy rounds')
    groups, waits = [], {}
    for original,p in ordered:
        def completed(boundary):
            return [j for j,(_,prior) in enumerate(ordered) if prior['wait']<boundary]
        group = dict(epoch=0,rounds=[original],loads=[p['load']],stores=[p['store']],waits=[p['wait']],
                     registers=[p['register']],bytes_per_warp=32*p['lane_bytes'])
        if len(pairs)>1:
            group.update(issue_after=completed(p['load']),store_after=completed(p['store']))
        groups.append(group)
        waits.setdefault(p['wait'],dict(line=p['wait'],threshold=p['threshold'],completed=[]))[
            'completed'].append(p['load'])
    return dict(groups=groups,waits=[waits[n] for n in sorted(waits)],path_verified=True,
                **({'pair':pairs[0]} if 'pair' in spec else {'pairs':pairs}))


def verify_guard(lines, spec, begin, end):
    """A single prefix of threadIdx.x under a reviewed compare/skip guard."""
    n = spec['active_threads']
    ld, st = spec['lines']
    guard = spec['guard_line']
    require(type(n) is int and 0<n<=32*spec['warps'] and begin<guard<ld<st<end,
            'invalid masked copy bounds')
    seq = list(instructions(lines,guard,ld-1))
    require(len(seq)>=3 and [x[1] for x in seq[:3]]==['v.cmp.lt.i32','s.lop.emsk','s.cbr.az'],
            'unsupported active mask')
    cmp, mask, branch = [x[2] for x in seq[:3]]
    fields = [s.strip() for s in cmp.split(',')]
    target = branch.split(',')[-1].strip()
    require(len(fields)==3 and int(fields[2],0)==n and fields[1]==spec['thread_register']
            and re.fullmatch(r'sreg\d+,\s*'+re.escape(fields[0])+r'\s*#\s*0x8',mask)
            and re.fullmatch(r'emsk,\s*BB\d+_\d+',branch)
            and lines[st].strip().startswith(target+':')
            and all(op in ('s.mull.i32','v.add.i32') and args.split(',')[0]!=fields[1]
                    for _,op,args in seq[3:]),'prefix mask or branch target mismatch')
