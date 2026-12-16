"""Sensitivity experiment on manually reviewed E8M0 decode paths. No kernel time inputs."""
from copy import deepcopy
from collections import Counter
from gtsim_sdk_pairs import instructions
from gtsim_sdk_ledger import ledger
from gtsim_region_schema import require


def mask_windows(lines):
    # One normal path, not an estimate of divergent paths or a fixed flush penalty.
    code=list(instructions(lines,1,len(lines)))
    ld=[i for i,(_,op,_) in enumerate(code) if op.startswith('vmem.ld.b8')]
    groups=[]
    for i,j in zip(ld,ld[1:]+[len(code)]):
        starts=[n for n in range(i,j) if code[n][1]=='v.cmp.lt.i16' and code[n][2].endswith(', 0xff')]
        require(starts and any(x=='s.wait' and y=='vldcnt(0)' for _,x,y in code[i:starts[0]]),
                'missing load or counter wait')
        branches=0
        for begin,limit in zip(starts,starts[1:]+[j]):
            stop=next((z for z in range(begin,limit) if code[z][1:]==('s.wait','pipe_flush')),None)
            require(stop and stop+2<limit,'missing execution mask restore')
            part=code[begin:stop+3]
            h=Counter(op for _,op,_ in part)
            require(h['v.cmp.ne.i16']==1 and h['s.lop.emsk']==3 and h['s.xor.b32']>=2 and
                    sum(x=='s.or.b32' and y.startswith('emsk,') for _,x,y in part)==2 and
                    h['s.cbr.az']<=1 and any(x=='v.shll.b32' and y.endswith(', 0x17') for _,x,y in part),
                    'unreviewed conversion path')
            branches+=h['s.cbr.az']
        groups.append((len(starts),branches))
    require(groups and len(groups)%3==0 and groups==groups[:len(groups)//3]*3,
            'unmatched steady and peeled paths')
    return groups[:len(groups)//3]


def with_dependencies(src,lines):
    # Each warp has its own dependency path. Its issue demand was already
    # charged to SIMD by the reviewed DSL. Join both predecessors rather
    # than charging service then adding the entire latency again.
    plan=mask_windows(lines)
    d=deepcopy(src)
    sites=0
    warps=d['cta']['warps']
    for t in d['templates']:
        ops=t['operations']
        work=[x for x in ops if x['kind']=='vector_issue' and x['id'].endswith('_decode')]
        if not work:
            continue
        require(len(work)==warps*len(plan),'incomplete per-warp scale path')
        sites+=1
        extra={}
        for j,x in enumerate(work):
            count,branch=plan[j//warps]
            require(x['lane_ops']==3*32*count and len(x['depends'])==1,'decode work mismatch')
            # Two dependent comparisons. Scalar proxy: 3 mask updates, 2
            # XOR, 2 restores, 1 wait issue, and optional branch. No charge
            # for unknown stall cycles. Shift already charged as SIMD work.
            extra[x['id']]=dict(kind='mask_chain',id=x['id']+'_mask',
                compare_steps=2*count,mask_steps=8*count+branch,
                depends=list(x['depends']),source='reviewed E8M0 mask path, estimated latency')
        out=[]
        used=set()
        for op in ops:
            for dep in list(op.get('depends',[])):
                if dep in extra:
                    op['depends'].append(extra[dep]['id'])
                    used.add(dep)
            out.append(op)
            if op['id'] in extra:
                out.append(extra[op['id']])
        require(used==extra.keys(),'unconsumed decode path')
        t['operations']=out
    require(sites==4 and ledger(src)==ledger(d),'unexpected sites or changed work')
    return d
