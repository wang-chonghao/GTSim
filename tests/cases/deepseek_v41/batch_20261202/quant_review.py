"""Normal-path quantization. Preserve observable writes and region ordering."""
from collections import Counter
import copy,re
from gtsim_region_schema import require
from gtsim_sdk_pairs import instructions
from gtsim_sdk_ledger import check_contract,ledger


def lower(src,lines):
    d=copy.deepcopy(src)
    c=d['analysis']['copy_calibration']
    start,=[n for n,l in enumerate(lines,1) if l.strip().startswith(c['kernel']+':')]
    end=next(i for i,x,y in instructions(lines,start,len(lines)) if x=='simt.exit')
    code=list(instructions(lines,start,end))
    mem=[(n,x,y.split(',')[0]) for n,x,y in code if x.startswith(('vmem.ld','tsm.ld','tsm.st','vmem.st'))]
    loads=[x for n,x,_ in mem if x.startswith('tsm.ld')]
    paths=['vmem.ld','tsm.st']+['tsm.ld']*len(loads)+['vmem.st','tsm.st','vmem.st']
    require(len(loads)<=1 and len(paths)==len(mem) and
            all(op.startswith(p+'.') for (_,op,_),p in zip(mem,paths)) and
            mem[0][2]==mem[1][2] and mem[-2][2]==mem[-1][2],
            'TSM forwarding pattern changed')
    def width(op):
        m=re.fullmatch(r'(?:vmem|tsm)\.(?:ld|st)\.b32x(2|4)(?:\.sign)?',op)
        require(m,'unverified vector width')
        return int(m[1])*4
    require(width(mem[0][1])==width(mem[1][1]) and width(mem[-1][1])==width(mem[-2][1]),
            'forwarded width changed')
    require(all(o in ('s.wait','s.nop') for i,o,y in code if mem[-2][0]<i<mem[-1][0]),
            'store payload clobber risk')
    begin=mem[0][0]
    seq=[(n,x,y) for n,x,y in code if n>=begin]
    h=Counter(x for n,x,y in seq)
    useful=ledger(src)[0]
    require(d['cta']['warps']==4 and useful['lane:shuffle_xor']==128*h['v.shuffle.bfly.b32']
            and useful['lane:div']==128*h['v.rcp.f32'] and h['v.cmp.div.chk.f32']==h['v.rcp.f32']
            and h['v.fma.f32.rtte']==6*h['v.rcp.f32'],'lane or normal-path mismatch')
    expected=['v.rcp.f32']+['v.fma.f32.rtte']*2+['v.mul.f32']+['v.fma.f32.rtte']*4
    for pos,(_,op,_) in enumerate(seq):
        if op=='v.rcp.f32':
            group=[x for _,x,_ in seq[pos:pos+10] if x.startswith(('v.rcp','v.fma','v.mul.f'))]
            require(group[:8]==expected,'unrecognized reciprocal sequence')
    ports=[(t,x) for t in d['templates'] for x in t['operations'] if x.get('port')=='TSM']
    require(len(ports)==7 and len(d['phases'])==1 and d['phases'][0]['iterations']==1,'unexpected TSM sites')
    skip=[ports[-1]]+([] if loads else [ports[4]])
    for t,x in skip:
        require(x is t['operations'][0] and not x['depends'] and t['chunks']==1,'unsupported TSM source')
        t['operations'][0]=dict(id=x['id'],kind='delay',cycles=0,source='register payload reused by SDK')
        t['evidence']='Register forwarding. TSM writes and original region dependencies retained.'
    for t in d['templates']:
        out=[]
        for x in t['operations']:
            if x.get('op')!='div':
                out.append(x)
                continue
            require(x['dtype']=='float32' and x['kind']=='vector','unreviewed division')
            deps=x['depends']
            for j,op in enumerate(('rcp','fma','fma','mul','fma','fma','fma','fma')):
                key=x['id'] if j==7 else x['id']+'_div'+str(j)
                out.append(dict(x,id=key,op=op,depends=deps,semantic_op='div',
                                semantic_elements=x['elements'] if not j else 0))
                deps=[key]
            t['evidence']='Normal reciprocal sequence. Denormal and exception handling excluded.'
        t['operations']=out
    record=check_contract(src,d)
    work=ledger(d)[0]
    require(work['lane:rcp']==useful['lane:div'] and work['lane:fma']==6*useful['lane:div']
            and work['port:TSM']==128*sum(width(x) for n,x,y in mem if x.startswith('tsm.')),
            'physical service mismatch')
    record.update(asm=mem,fast_divisions_per_lane=h['v.rcp.f32'],
                  limitations=['normal FP32 path only','no instruction issue or masked lane timing audit',
                               'assumed SFU reciprocal rate','reduction and casts not fully reconciled'])
    return d,record
