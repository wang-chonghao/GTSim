"""Replay frozen SDK examples. Run in the unpacked audit directory with repo/scripts on sys.path."""
from pathlib import Path
import sys,json,copy
if len(Path(__file__).resolve().parents)>4:
    scripts=Path(__file__).resolve().parents[4]/'scripts'
    if (scripts/'gtsim_sdk_ledger.py').exists():
        sys.path.insert(0,str(scripts))
from collections import Counter
from gtsim_sdk_ledger import visits,histogram,check_contract,ledger
from gtsim_sdk_review import require,sha,load,data,compare
from gtsim_sdk_pairs import instructions

FROZEN_PAIRS = {
    "27d95b22cef45dfa338867572f94c58fe6ff887b0fec2ca4a594d0a2ea28d95c": "2f6e31474afb792eee6b036207fc0bcb19c515becd52a140653fa92415aa37c3",
    "71a35fd3ba9b437ffa4b2d6b63e8a1b6493f50c780110b107e085c961f01677d": "692adae3870d85173ea77cfd076135984c6d8bee48f066cdf230dc5a66c90c67",
    "15265b2253e74dc16f24388b07b107bfe169dd2a964012aab8612f3341b11901": "9120c9b6b17b85562397059346d8f8cbf38861fd06ad3dd16c5dfffbe38136ce",
    "2e144c9ed756a195e4ee2d9ccb061073d1b0354a460e3497512ef42b8747d068": "8ea9a9e4056061a9fdabc5b832c1a93e16be042a902f574fda799b72a34ae071"
}


def ensure(ok,msg='unrecognized case'):
    require(ok,msg)

def bind(root):
    inp=root/'checked.json'
    receipt=load(root/'receipt.json')
    asm=data(root/'kernel.s.gz')
    ensure(FROZEN_PAIRS.get(sha(asm))==sha(inp.read_bytes()),'unreviewed PASM or parent DSL')
    a,b=load(root/'fast.json'),load(inp)
    p,q=load(root/'fast.check.json'),load(root/'checked.check.json')
    audit=load(root/'audit.json')
    for name,doc,report in [('fast',a,p),('checked',b,q)]:
        ensure(sha((root/(name+'.json')).read_bytes())==report['emitted_region_sha256'])
        ensure(report['status']=='validated' and report['analysis']['copy_calibration']==doc['analysis']['copy_calibration'])
    comp=compare(a,b,p,q)
    ensure(comp['status']=='structural_checks_passed')
    c=b['analysis']['copy_calibration']
    ensure(q['input_sha256']==sha((root/'bundle.json.gz').read_bytes()))
    ensure(q['inputs_sha256']==sha((root/'tile_inputs.json').read_bytes()))
    ensure(c['pasm_sha256']==sha(asm)==receipt['pasm_sha256']==audit['pasm_sha256'])
    ensure(c['receipt_sha256']==sha((root/'receipt.json').read_bytes()))
    ensure(c['bundle_sha256']==receipt['bundle_sha256']==audit['bundle_sha256'])
    lines=asm.decode().splitlines()
    first,last=audit['lines']
    ensure(lines[first-1].split(':')[0].strip()==c['kernel'])
    end=next(n for n,x,_ in instructions(lines,first,last) if x=='simt.exit')
    return b,lines,first,end,receipt['kernels'][c['kernel']]['refinements']

def loop_bounds(lines,first,last,target,op):
    start,=[n for n in range(first,last) if lines[n-1].strip().startswith(target+':')]
    end,=[n for n,x,y in instructions(lines,start,last) if x==op and y.endswith(', '+target)]
    return start,end

def link_fragments(phase,idx,ts,warps):
    # Attach the second immutable GM read to its predecessor per warp.
    # Its register write stays in its original region behind all original hazards.
    left,right=phase['regions'][idx:idx+2]
    lt,rt=ts[left['template']],ts[right['template']]
    m1,m2=lt['operations'][:-1],rt['operations'][:-1]
    c1,c2=lt['operations'][-1],rt['operations'][-1]
    ensure(len(m1)==16*warps and len(m2)==2*warps and c1['op']==c2['op']=='cast')
    ensure(all(x['kind']=='memory' and x['access']=='read' and x['path']=='kvd' for x in m1+m2))
    ensure({x['allocation'] for x in m2}=={'global3'} and
           {x['allocation'] for x in m1}=={'global4'})
    chains=[None]*warps
    out=[]
    for prefix,group in [('lhs',m1),('rhs',m2)]:
        for j,x in enumerate(group):
            i,w=divmod(j,warps)
            ensure(x['id']==f'frag{i}w{w}' and x['depends']==([f'frag{i-1}w{w}'] if i else []))
            name=prefix+x['id']
            out.append(dict(x,id=name,depends=[chains[w]] if chains[w] else []))
            # One existing cast covers the v.cnvt. Two comparisons and one
            # shift per normal E8M0 conversion remain. No branch-frequency fit.
            chains[w]=name+'_decode'
            out.append(dict(id=chains[w],kind='vector_issue',lane_ops=3*32,depends=[name]))
    lt['operations']=out+[dict(c1,depends=chains)]
    rt['operations']=[dict(c2,depends=[])]
    left['reads'].extend(right['reads'])
    right['depends'].append(dict(region=left['id'],distance=0,lanes='same',event='complete',
                                  view=right['reads'][0],reason='joined per-warp scalar reads before register publication'))
    lt['evidence']='PASM vldcnt(0) and decode in each warp. Two immutable read streams. Cast service pooled at join.'
    rt['evidence']='Second register publication after paired reads, retaining loop hazards'

def expert(d,lines,first,end,spec):
    steps=sum(p['iterations']*sum(d['analysis']['region_origins'][r['id']] in
              ('op14','op24','op32') for r in p['regions']) for p in d['phases'])
    ensure(steps in (72,160) and d['grid'][0]*steps==2880)
    ensure(d['grid'][1:] in ([1,1],[8,1]) and d['cta']['warps']==4 and d['lanes']==1)
    start,back=loop_bounds(lines,first,end,'BB0_3','s.cbr.az')
    block=list(instructions(lines,start,back))
    cmp,=[y for i,x,y in block if x=='s.cmp.eq.i32' and y.endswith(', '+hex(steps-2))]
    ensure(cmp.startswith('sreg2, ') and block[-1][2]=='sreg2, BB0_3')
    reg=cmp.split(', ')[1]
    counter='sreg[6:7]' if reg=='sreg6' else reg
    ensure(any(x.startswith('s.mov.b') and y==counter+', 0x0' for i,x,y in instructions(lines,first,start)))
    ensure(any(x.startswith('s.add.i') and y==counter+', '+counter+', 0x1' for i,x,y in block))
    rows=visits(lines,first,end,[(start,back,steps-2)])
    h=histogram(rows)
    ensure(h['tsm.ld.mat.b32x4']==5*steps and h['v.mm.f32.f8.e4m3.e4m3.m16n16k32']==4*steps)
    ensure(h['v.mul.f32']==h['v.fma.f32.rtte']==32*steps)
    ensure(h['v.cnvt.f32.f16']==32*steps and h['v.pcnvt.e4m3x2.f32x2.rtte']==16*steps)
    ensure(h['v.pcnvt.bf16x2']==16)
    ensure(not any(x=='v.mov.b32' and y.endswith(', 0x0') for i,x,y,n in rows if i>=start))
    ensure(sum(n for i,x,y,n in rows if x.startswith('vmem.ld.b8'))==18*steps)
    ensure(sum(n for i,x,y,n in rows if x.startswith('vmem.ld.b32x'))==2*steps)
    ensure(sum(n for i,x,y,n in rows if x.startswith('vmem.st.b32x4'))==4)
    ensure(h['v.cnvt.u32.u16']==h['v.cmp.lt.i16']==h['v.cmp.ne.i16']==18*steps)
    loads=[(i,n) for i,x,y,n in rows if x.startswith('vmem.ld.b8')]
    groups=[sp for sp in spec.values() if sp['kind']=='fragment_reads']
    ordered=sorted(groups,key=lambda sp:sp['lines'][0])
    ensure([x['load'] for sp in ordered for x in sp['loads']]==[i for i,n in loads])
    for (ld,_),(nxt,_) in zip(loads,loads[1:]+[(end,1)]):
        seq=list(instructions(lines,ld,nxt-1))
        ensure(any(x=='s.wait' and y=='vldcnt(0)' for _,x,y in seq))
        ensure(any(x=='v.shll.b32' and y.endswith(', 0x17') for _,x,y in seq))
    ts={x['id']:x for x in d['templates']}
    ensure(not any(o.get('allocation') in ('global3','global4') and o['access']!='read'
                   for t in ts.values() for o in t['operations'] if o['kind']=='memory'))
    pairs=post=clears=0
    for phase in d['phases']:
        for idx,r in enumerate(phase['regions']):
            t=ts[r['template']]
            origin=d['analysis']['region_origins'][r['id']]
            ops=t['operations']
            if origin in ('op14','op24','op32'):
                link_fragments(phase,idx,ts,4)
                pairs+=phase['iterations']
            if [o.get('op') for o in ops]==['mul','mul','add']:
                ensure(ops[2]['depends']==[ops[1]['id']] and ops[1]['depends']==[ops[0]['id']])
                t['operations']=[ops[0],dict(ops[2],op='fma',depends=[ops[0]['id']])]
                t['evidence']='PASM v.mul then v.fma, two lane instructions and three FLOP per output'
                post+=phase['iterations']
            if r['writes']==['v0'] and ops[0].get('op')=='fill':
                t['operations']=[dict(id='overwrite',kind='delay',cycles=0,source='MMA has no accumulator input')]
                t['evidence']='No explicit partial-result clear. Keep ordering and retain final accumulator initialization.'
                clears+=phase['iterations']
    ensure((pairs,post,clears)==(steps,steps,steps+1))
    l=ledger(d)[0]
    ensure(l['lane:fma']==l['lane:mul']==h['v.mul.f32']*128 and l['lane:add']==0)
    ensure(l['cube_flop']==4*steps*4*2*16*16*32 and l['port:MATRIX_TSM_READ']==5*steps*4*512)
    ensure(l['request:read']==steps*(128*24+16*4*4+2*4*8))
    ensure(l['port:TSM']==steps*(128*(24+16+32))+16384 and l['request:write']==8192)
    ensure(l['lane:fill']==4096)
    return dict(loop=[start,back,steps-2],static_visits_per_warp=dict(h),scale_rounds_per_warp=18*steps,
                scale_lane_bytes_per_cta=18*steps*128,scale_request_bytes_per_cta=steps*320,
                scale_address_bytes_per_cta=steps*160,
                limitations=['masked conversion and address issue proxy','not all scalar/control instructions modeled',
                             'B and A cast publication pooled after per-warp chains',
                             'tail multiply/accumulate scheduled at tile boundaries','unverified hardware binary'])


def sinkhorn(d,lines,first,end,spec):
    ensure(d['grid'] in ([32,1,1],[256,1,1]) and d['cta']['warps']==2)
    begin,back=loop_bounds(lines,first,end,'BB1_31','simt.rcbr.n')
    rows=visits(lines,first,end,[(begin,back,19)])
    ins={i:(x,y) for i,x,y,n in rows}
    ensure(ins[717]==('v.mov.b32','vreg19, 0x13') and ins[840]==('v.add.i32','vreg19, vreg19, 0xffffffff')
        and ins[841]==('v.cmp.eq.i32','sreg2, vreg19, 0x0') and back==842)
    ensure(ins[316][1].endswith('vreg17, 0x18') and ins[333][1].endswith('vreg17, 0x4')
        and ins[558]==('v.and.b32','vreg18, vreg17, 0xf') and ins[845][1].endswith('vreg17, 0x10'))
    ensure(ins[448][0]=='s.blksyn.defer' and 'vreg18' in ins[565][1] and 'vreg18' in ins[567][1])
    ensure(ins[560][0]=='smem.ld.b32')
    # Branch visits are only a static envelope. Account for finite normal
    # arguments and leave both reciprocal exceptions and slow calls separate.
    h=histogram(rows)
    ensure(h['v.shuffle.bfly.b32']==82 and h['v.cmp.div.chk.f32']==40 and h['simt.rcbr.t']==40)
    ensure(sum(n for i,x,y,n in rows if x=='s.wait' and y=='pipe_flush' and i>=begin)==38)
    ts={t['id']:t for t in d['templates']}
    for name,base in [('r1',350),('r2',464),('r3',577)]:
        t=ts[name]
        ops=t['operations']
        ensure(t['execution']=='dag' and ins[base]==('v.fma.f32.rtte','vreg4, sreg2, vreg5, vreg4'))
        ensure(ins[base-1]==('s.wait','vldcnt(0), sldcnt(0), tsmcnt(0)'))
        ensure([o.get('op',o['kind']) for o in ops[:5]]==['port','memory','mul','memory','add'])
        out=[ops[0],ops[1],ops[3],dict(ops[4],op='fma',depends=['o0','o1','o3'])]
        if name=='r3':
            ensure(out[0]['bytes']==64 and out[1]['logical_bytes']==4 and out[2]['logical_bytes']==64)
            out[0]['bytes']*=2
            for m in out[1:3]:
                m['repeat']=2
                m['logical_bytes']*=2
        else:
            ensure([o.get('op',o['kind']) for o in ops[5:]]==['sub','exp','add','div',
                 'add' if name=='r1' else 'mul','memory'])
            # Both sigmoid branches execute on four lanes. Each expansion
            # retains its source semantic FLOP once, independent of PASM count.
            def emit(line,op,deps,semantic=None):
                ensure(ins[line][0].split('.')[1] in {
                       'sub':['add'],'compare':['cmp'],'shift':['shll'],'bitwise':['and']}.get(op,[op]))
                out.append(dict(id='p'+str(line),kind='vector',op=op,dtype='float32',
                                elements=4,depends=deps,semantic_op=semantic or op,
                                semantic_elements=4 if semantic else 0))
                return out[-1]['id']
            x=emit(base+2,'sub',['o4'],'sub')
            y=emit(base+4,'fma',[x])
            y=emit(base+5,'max',[y])
            y=emit(base+6,'min',[y])
            y=emit(base+7,'fma',[y])
            z=emit(base+8,'add',[y])
            scale=emit(base+9,'shift',[y])
            z=emit(base+10,'fma',[x,z])
            z=emit(base+12,'fma',[x,z])
            z=emit(base+13,'exp2',[z],'exp')
            den=emit(base+15,'fma',[z,scale],'add')
            chk=emit(base+17,'add',[den])
            chk=emit(base+18,'bitwise',[chk])
            chk=emit(base+20,'compare',[chk])
            inv=emit(base+77,'rcp',[den,chk],'div')
            res=emit(base+78,'fma',[den,inv])
            res=emit(base+79,'fma',[inv,res])
            val=emit(base+85,'add',[res],ops[9]['op'])
            out.append(dict(ops[-1],depends=[val]))
        t['operations']=out
        t['evidence']='PASM fused input, per-warp unique addresses, finite normal path only'
    regs={r['id']:r for r in d['phases'][0]['regions']}
    fence,=[e for e in regs['r2']['depends'] if e['region']=='r1' and e['lanes']=='all']
    regs['r3']['depends'].append(dict(fence))
    for name,line in [('r7',624),('r9',682),('r11',741),('r13',800)]:
        t=ts[name]
        ops=t['operations']
        pos,=[idx for idx,o in enumerate(ops) if o['op']=='rcp']
        rcp=ops[pos]
        ensure(ins[line][0]=='v.cmp.div.chk.f32' and rcp['elements']*rcp['replicas']==64)
        check=dict(rcp,id='div_check',op='compare',semantic_elements=0)
        ops.insert(pos,check)
        rcp['depends']=['div_check']
        if name=='r13':
            ops.append(dict(id='loop_sub',kind='vector',op='add',dtype='int32',elements=64,
                           depends=[ops[-1]['id']],semantic_op='add',semantic_elements=0))
            ops.append(dict(id='loop_test',kind='vector',op='compare',dtype='int32',elements=64,
                           depends=['loop_sub'],semantic_op='compare',semantic_elements=0))
        t['evidence']='PASM guarded division, finite normal path. Preserve back-edge test. No fitted flush delay.'
    c=ledger(d)[0]
    ensure(c['lane:shuffle_xor']==82*64 and c['lane:rcp']==40*64+8 and c['lane:exp2']==64+8)
    ensure(c['lane:compare']==(40+19)*64+8 and c['request:read']==96+2*(4+16)+2*(4+64))
    ensure(c['port:TSM']==96+2*16+2*64 and c['request:write']==96)
    ensure(c['lane:fma']==(1+4+40*6)*64+8*(1+5+2))
    return dict(loop=[begin,back,19],static_visits_per_warp_including_alternatives=dict(h),
          main_guarded_divisions_per_warp=40,loop_pipe_flush_per_warp=38,
          limitations=['normal branch only, exceptional calls not observed','pipe_flush and branch control have no independent latency',
                       'TSM read service uses unique addresses per warp','scalar uniform load through KVD proxy',
                       'reciprocal throughput borrowed from exp2','unverified hardware binary'])

def write(file,obj):
    file.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def build(root):
    d,*args=bind(root)
    orig=copy.deepcopy(d)
    if d['analysis']['copy_calibration']['kernel']=='fp4_gemm_kernel__kernel':
        result=expert(d,*args)
    else:
        result=sinkhorn(d,*args)
    joins=[(r['id'],s['id']) for p in d['phases'] for r,s in zip(p['regions'],p['regions'][1:])
           if any(e['reason'].startswith('joined per-warp') for e in s['depends'])]
    result.update(check_contract(orig,d,joins))
    result['joined_reads']=joins
    source,first,end,_=args
    rows=visits(source,first,end,[result['loop']])
    control=Counter()
    for _,op,arg,count in rows:
        if op=='s.wait' or op.startswith('s.blksyn'):
            control[op+' '+arg]+=count
    result['control_visits_per_warp']=dict(control)
    result['parent_sha256']=sha((root/'checked.json').read_bytes())
    result['pasm_sha256']=d['analysis']['copy_calibration']['pasm_sha256']
    result['scope']='hand-reviewed derivative. Parent PASM receipt covers parent operations only.'
    d['analysis']['manual_review']=dict(parent=result['parent_sha256'],scope=result['scope'])
    write(root/'strict.json',d)
    result['strict_sha256']=sha((root/'strict.json').read_bytes())
    write(root/'ledger.json',result)
    print(root.name,result['delta'],flush=True)

if __name__=='__main__':
    for r in sys.argv[1:]:
        build(Path(r))
