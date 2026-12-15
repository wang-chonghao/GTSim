"""Reviewed 32x128x32 FP8 two-stage example. Never dispatch by measured time."""
from strict_cases import ensure,loop_bounds
from gtsim_sdk_pairs import instructions
from gtsim_sdk_ledger import visits,histogram,ledger,check_contract
import copy,re


def scales(left,right,templates,steps):
    a,b=(templates[x['template']] for x in (left,right))
    ma,ca=a['operations']
    mb,cb=b['operations']
    for mem,cast,alloc,count,replicas in [(ma,ca,'global3',32,2),(mb,cb,'global4',4,16)]:
        ensure(mem['access']=='read' and mem['path']=='kvd' and not mem['depends']
               and mem['allocation']==alloc and mem['repeat']==1 and mem['logical_bytes']==count)
        base=mem['ranges'][0][0]
        ensure(mem['ranges']==[[base+i*steps,base+i*steps+1] for i in range(count)])
        ensure(cast['op']=='cast' and cast['dtype']=='float8_e8m0fnu' and cast['output_dtype']=='float32'
               and cast['replicas']*cast['elements']==128*replicas and cast['depends']==[mem['id']])
    ops=[]
    last=[None]*4
    for j,src in enumerate([ma,ma,mb,mb]):
        for w in range(4):
            # HG: two 8-row groups per warp on A, two broadcast bytes on B.
            start=16*(w%2)+8*j if j<2 else 2*(w//2)+j-2
            size=8 if j<2 else 1
            name=f'scale{j}w{w}'
            ops.append(dict(src,id=name,ranges=src['ranges'][start:start+size],logical_bytes=size,
                            depends=[last[w]] if last[w] else []))
            # Extra normal-path issue work only. Preserve the existing conversions.
            last[w]=name+'_decode'
            ops.append(dict(id=last[w],kind='vector_issue',lane_ops=3*32*(1 if j<2 else 8),depends=[name]))
    a['operations']=ops+[dict(ca,depends=last)]
    b['operations']=[dict(cb,depends=[])]
    left['reads'].extend(right['reads'])
    right['depends'].append(dict(region=left['id'],distance=0,lanes='same',event='complete',
                                  view=right['reads'][0],reason='publish after both immutable scale streams'))
    a['evidence']='Four serial vmem.ld.b8 per warp. Each E8M0 decode adds two comparisons and a shift.'
    b['evidence']='B publication retains original edges. Cast services pooled at join.'


def review(src,lines,hg):
    d=copy.deepcopy(src)
    c=d['analysis']['copy_calibration']
    ensure(c['sync_origins']==c['calibrated_origins']==6 and c['covered_bytes']==c['sync_bytes'])
    ensure(d['cta']['warps']==4 and d['lanes']==1)
    steps=sum(p['iterations']*sum(d['analysis']['region_origins'][r['id']] in
              ('op8','op17','op23') for r in p['regions']) for p in d['phases'])
    first,=[n for n,line in enumerate(lines,1) if line.strip().startswith(c['kernel']+':')]
    end=next(n for n,x,_ in instructions(lines,first,len(lines)) if x=='simt.exit')
    start,back=loop_bounds(lines,first,end,'BB0_3','s.cbr.az')
    seq=list(instructions(lines,first,end))
    cmp,=[y for i,x,y in seq if start<i<back and x=='s.cmp.eq.i32' and y.endswith(', '+hex(steps-2))]
    reg=cmp.split(', ')[1]
    idx=int(reg[4:])
    choices=[reg,f'sreg[{idx}:{idx+1}]']
    counter,=[r for r in choices if any(start<i<back and x.startswith('s.add.i') and
              y==f'{r}, {r}, 0x1' for i,x,y in seq)]
    ensure(any(i<start and x.startswith('s.mov.b') and y==counter+', 0x0' for i,x,y in seq))
    ensure(cmp.startswith('sreg2, ') and lines[back-1].split()[-2:]==['sreg2,','BB0_3'])
    rows=visits(lines,first,end,[(start,back,steps-2)])
    h=histogram(rows)
    ensure(h['v.mm.f32.f8.e4m3.e4m3.m16n16k32']==4*steps and h['tsm.ld.mat.b32x4']==5*steps)
    ensure(h['v.mul.f32']==h['v.fma.f32.rtte']==steps*32)
    ensure(h['v.cmp.lt.i16']==h['v.cmp.ne.i16']==steps*18)
    ensure(sum(n for i,x,y,n in rows if x=='v.shll.b32' and y.endswith(', 0x17'))==steps*18)
    loads=[(i,n) for i,x,y,n in rows if x.startswith('vmem.ld.b8')]
    ensure([n for i,n in loads]==[steps-2]*4+[1]*8)
    for (ld,_),(next_ld,_) in zip(loads,loads[1:]+[(end,1)]):
        ensure(any(x=='s.wait' and y=='vldcnt(0)' for _,x,y in instructions(lines,ld,next_ld-1)))
    # Check generated HG arithmetic independently of the DSL's row intervals.
    for name,constants in [('a',[16*steps,8*steps,steps]),('b',[4*steps,2*steps,steps])]:
        indexes=[s.split('scales_'+name+'[')[1].split(']')[0] for s in hg.splitlines() if 'scales_'+name+'[' in s]
        ensure(len(indexes)==3)
        for text in indexes:
            ensure('threadIdx.x' in text and ('& 63' in text and '& 31' in text and '>> 2' in text and '>> 5' in text
                                           if name=='a' else '>> 6' in text))
            ensure([int(x) for x in re.findall(r'\* (\d+)',text)][-3:]==constants)
    ts={x['id']:x for x in d['templates']}
    ensure(not any(o.get('allocation') in ('global3','global4') and o['access']!='read'
                   for t in ts.values() for o in t['operations'] if o['kind']=='memory'))
    joins=[]
    for phase in d['phases']:
        for i,r in enumerate(phase['regions']):
            t=ts[r['template']]
            ops=t['operations']
            if d['analysis']['region_origins'][r['id']] in ('op8','op17','op23'):
                nxt=phase['regions'][i+1]
                scales(r,nxt,ts,steps)
                joins.append((r['id'],nxt['id']))
            if [o.get('op') for o in ops]==['mul','mul','add']:
                ensure(ops[2]['depends']==[ops[1]['id']] and ops[1]['depends']==[ops[0]['id']])
                t['operations']=[ops[0],dict(ops[2],op='fma',depends=[ops[0]['id']])]
                t['evidence']='PASM v.mul then v.fma'
            if r['writes']==['v0'] and ops[0].get('op')=='fill':
                t['operations']=[dict(id='overwrite',kind='delay',cycles=0,source='MMA has no accumulator input')]
                t['evidence']='Partial accumulator overwritten, final accumulator retained'
    l=ledger(d)[0]
    ensure(l['lane:fma']==l['lane:mul']==h['v.mul.f32']*128 and l['lane:add']==0)
    ensure(l['cube_flop']==steps*4*4*2*16*16*32 and l['port:MATRIX_TSM_READ']==steps*5*4*512)
    ensure(l['request:read']==steps*(128*40+72) and l['port:TSM']==steps*128*40+16384)
    ensure(l['lane:fill']==4096 and l['request:write']==8192 and l['lane:cast']==steps*128*18)
    result=check_contract(src,d,joins)
    result.update(loop=[start,back,steps-2],steps=steps,static_visits_per_warp=dict(h),joined_reads=joins,
                  scale_rounds_per_warp=steps*4,scale_request_bytes_per_cta=steps*72,
                  scale_address_bytes_per_cta=steps*36,
                  limitations=['masked branch and issue proxy','no scalar/control timing',
                               'cast service pooled at join','no dynamic PC evidence'])
    return d,result
