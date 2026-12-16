"""Fixed-profile PPU15 CV attention: explicit full-window softmax, no quantization."""
import argparse
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
from gtsim_region_model import Profile, Program
from gtsim_region_runtime import Simulator

TOKENS, HEADS, DIM, WINDOW = 256, 64, 512, 128


def build(heads=64, chunk=64, overlap=False, columns=512):
    assert HEADS % heads == heads % chunk == DIM % columns == 0
    assert chunk in (16, 32, 64) and columns in (32, 64, 128, 256, 512)
    # One rolling KV window per query token: [t,t+128). K and V alias.
    sizes = dict(Q=TOKENS*HEADS*DIM*2, KV=(TOKENS+WINDOW-1)*DIM*2,
                 O=TOKENS*HEADS*DIM*4)
    shifts = dict(Q=[heads*DIM*2, HEADS*DIM*2, 0, 0, 0],
                  KV=[0, DIM*2, 0, 0, 0], O=[heads*DIM*4, HEADS*DIM*4, 0, 0, 0])
    tsm = heads*DIM*2 + WINDOW*DIM*2 + heads*WINDOW*2
    # Scores, exp scratch, output and row state have disjoint register storage.
    # Cube operands remain in TSM: read operations charge the operand service,
    # not a software-managed full register copy (no reuse of a fictitious copy).
    regs = heads*(WINDOW*8 + DIM*4 + 32) + 16384
    alloc = {k: dict(storage='global', bytes=v, slots=1, lane_stride=0) for k,v in sizes.items()}
    alloc.update(shared=dict(storage='tsm', bytes=tsm, slots=1, lane_stride=0),
                 registers=dict(storage='register', bytes=regs, slots=1, lane_stride=0))
    views = {k: dict(allocation=k, offset=0, shape=[v], dtype='uint8') for k,v in sizes.items()}
    for k,n in dict(Q=heads*DIM*2,KV=WINDOW*DIM*2,O=heads*DIM*4).items():
        views[k].update(shape=[n],ranges=[[0,n]],shift=shifts[k])
    ops = []
    def add(name, kind, deps=(), **kw):
        ops.append(dict(id=name, kind=kind, depends=list(deps), **kw))
        return name
    def vec(name, op, count, deps, **kw):
        return add(name, 'vector', deps, op=op, dtype='float32', elements=count, **kw)
    def port(name, count, deps):
        return add(name, 'port', deps, port='TSM', bytes=count)
    def mem(name, buf, spans, deps=()):
        return add(name, 'memory', deps, allocation=buf, access='write' if buf=='O' else 'read',
                   path='kvd' if buf=='O' else 'l2', ranges=spans, shift=shifts[buf])
    q = mem('load_q','Q',[[0,heads*DIM*2]])
    kv = mem('load_kv','KV',[[0,WINDOW*DIM*2]])
    q = port('stage_q',heads*DIM*2,[q])
    kv = port('stage_kv',WINDOW*DIM*2,[kv])
    previous = []
    for first in range(0,heads,chunk):
        pre = f'h{first}_'
        deps = [q,kv] + ([] if overlap else previous)
        read = port(pre+'qk_read', (chunk+WINDOW)*DIM*2, deps)
        zero = vec(pre+'qk_clear','fill',chunk*WINDOW, deps)
        score = add(pre+'qk','cube',[read,zero],dtype='float16',mnk=[chunk,WINDOW,DIM])
        score = vec(pre+'scale','mul',chunk*WINDOW,[score])
        # 32 lanes/row, four columns/lane. Three local combines then five butterfly steps.
        def reduce(tag, op, source):
            x = vec(pre+tag+'_local',op,chunk*32*3,[source])
            for step in range(5):
                x = vec(pre+tag+f'_shuffle{step}','shuffle_xor',chunk*32,[x])
                x = vec(pre+tag+f'_combine{step}',op,chunk*32,[x])
            return x
        maximum = reduce('max','max',score)
        sub = vec(pre+'subtract','sub',chunk*WINDOW,[maximum])
        exp = vec(pre+'exp','exp',chunk*WINDOW,[sub])
        total = reduce('sum','add',exp)
        inv = vec(pre+'reciprocal','div',chunk,[total])
        norm = vec(pre+'normalize','mul',chunk*WINDOW,[exp,inv])
        cast = vec(pre+'cast','cast',chunk*WINDOW,[norm],output_dtype='float16')
        prob = port(pre+'prob_write',chunk*WINDOW*2,[cast])
        ends = []
        prev_column = []
        for col in range(0,DIM,columns):
            p = pre+f'v{col}_'
            read = port(p+'pv_read',(chunk*WINDOW+WINDOW*columns)*2,[prob]+prev_column)
            clear = vec(p+'clear','fill',chunk*columns,[prob]+prev_column)
            pv = add(p+'pv','cube',[read,clear],dtype='float16',mnk=[chunk,columns,WINDOW])
            spans = [[((first+r)*DIM+col)*4,((first+r)*DIM+col+columns)*4] for r in range(chunk)]
            ends.append(mem(p+'store','O',spans,[pv]))
            # Reuse the operand scratch only after Cube consumed it; stores are independent.
            prev_column = [pv]
        previous = ends
    return dict(schema='gtsim.region.v2',arch='ppu15',memory_model='effective-byte-hierarchy',
        request_quantum_bytes=16384,grid=[HEADS//heads,TOKENS,1],lanes=1,
        provenance='Handwritten DeepSeek-width window attention; FP16 inputs/probability, FP32 softmax/output',
        assumptions=['Model H=64,D=512,W=128; experiment chooses 256 queries with full rolling windows.',
            'No gather/sink/online softmax or quantization scales. K and V alias the same latent KV.',
            'Score stays in registers for Vector; probability stages through TSM for PV.',
            'TSM operand reads fully charged; current shared 128 B/cycle/CU profile unchanged.',
            '32 lanes per row; local and butterfly reductions explicitly charged. No physical layout certification.',
            'Normalized FP32 probabilities rounded once to FP16 before PV; row reciprocal then multiplication.',
            'Cold cache, final writeback included; hand DSL, not compiler-exported executable.'],
        cta=dict(warps=8,register_bytes=regs,tsm_bytes=tsm,source='Explicit non-overcommitted full tile buffers'),
        allocations=alloc,views=views,
        templates=[dict(id='attention',view='O',chunks=1,execution='dag',operations=ops,
            evidence='QK, complete row reductions, FP16 probability, PV; disjoint head output ownership')],
        phases=[dict(id='main',iterations=1,window=1,boundary_reason='All outputs complete',regions=[
            dict(id='attention',template='attention',reads=['Q','KV'],writes=['O'],depends=[])])])


def audit(doc):
    nx,ny,_ = doc['grid']; ops=doc['templates'][0]['operations']
    cube=sum(2*o['mnk'][0]*o['mnk'][1]*o['mnk'][2] for o in ops if o['kind']=='cube')*nx*ny
    assert cube == 4*TOKENS*HEADS*WINDOW*DIM
    writes=[]
    for y in range(ny):
        for x in range(nx):
            for o in ops:
                if o['kind']!='memory': continue
                delta=o['shift'][0]*x+o['shift'][1]*y
                for lo,hi in o['ranges']:
                    assert 0 <= lo+delta < hi+delta <= doc['allocations'][o['allocation']]['bytes']
                    if o['access']=='write': writes.append((lo+delta,hi+delta))
    end=0
    for lo,hi in sorted(writes):
        assert lo==end
        end=hi
    assert end==TOKENS*HEADS*DIM*4
    names={o['id'] for o in ops}
    assert len(names)==len(ops)
    assert all(set(o['depends'])<=names for o in ops)
    return dict(cube_flops=cube,output_bytes=end,unique_output_coverage=True,
                all_global_ranges_in_bounds=True)


def query_pipeline(heads, chunk, overlap, columns, group, prefetch, reuse_q=False, live_queries=None):
    """Full distinct Q/P slots; shared rolling KV union, no uncharged buffers.

    The next query's Q and one new KV row may be staged during current compute.
    Old KV rows remain live until all consumers finish. No modulo aliasing.
    """
    assert group in (1,2,4,8,16) and TOKENS % group == 0
    slots = group if live_queries is None else live_queries
    assert 1 <= slots <= group
    assert slots == group or reuse_q, 'Rolling state slots require explicit Q reuse'
    d=build(heads,chunk,overlap,columns)
    if group==1:
        assert not reuse_q, 'Q reuse requires multiple queries'
        return d
    base=d['templates'][0]['operations']; ops=[]; previous=[]
    for t in range(group):
        prefix=f't{t}_'
        for original in base:
            o=deepcopy(original);o['id']=prefix+o['id'];o['depends']=[prefix+x for x in o['depends']]
            if o['kind']=='memory':
                buf=o['allocation']; delta=t*(HEADS*DIM*(4 if buf=='O' else 2) if buf!='KV' else DIM*2)
                o['ranges']=[[lo+delta,hi+delta] for lo,hi in o['ranges']]
                o['shift'][1]*=group
                if buf=='KV' and t:
                    o['ranges']=[[(WINDOW+t-1)*DIM*2,(WINDOW+t)*DIM*2]]
                if o['access']=='read' and not prefetch:o['depends']+=previous
                if buf=='Q' and reuse_q and t:
                    # No hidden buffer for an early memory response: issue only
                    # after every preceding QK consumer releases the single Q slot.
                    o['depends'] += [f't{t-1}_'+a['id'] for a in base
                                     if a['kind']=='cube' and a['id'].endswith('_qk')]
                    if t>=slots:
                        # P/register slot t%slots is reused only after all previous
                        # output readers have completed. KV union remains disjoint.
                        o['depends'] += [f't{t-slots}_'+a['id'] for a in base
                                         if a['kind']=='memory' and a['access']=='write']
            if original['id']=='stage_kv' and t:
                o['bytes']=DIM*2
                o['depends'].append(f't{t-1}_stage_kv')
            ops.append(o)
        previous=[prefix+o['id'] for o in base if o['kind']=='memory' and o['access']=='write']
    d['templates'][0]['operations']=ops
    d['grid'][1]//=group
    for key in ('Q','KV','O'):
        d['views'][key]['shift'][1]*=group
        if key=='KV':spans=[[0,(WINDOW+group-1)*DIM*2]]
        else:
            step=HEADS*DIM*(4 if key=='O' else 2)
            size=heads*DIM*(4 if key=='O' else 2)
            spans=[[t*step,t*step+size] for t in range(group)]
        d['views'][key]['ranges']=spans
    regs=(d['cta']['register_bytes']-16384)*slots+16384
    tsm=(1 if reuse_q else group)*heads*DIM*2+slots*heads*WINDOW*2+(WINDOW+group-1)*DIM*2
    d['cta'].update(register_bytes=regs,tsm_bytes=tsm)
    d['allocations']['registers']['bytes']=regs
    d['allocations']['shared']['bytes']=tsm
    if reuse_q:
        d['assumptions'].append(f'{group} queries per CTA; ONE Q slot, distinct P/register slots; {WINDOW+group-1} shared KV rows retained. Q load waits for previous QK completion. Prefetch={prefetch}.')
        if slots<group:
            d['assumptions'].append(f'{slots} P/register slots reused modulo query index; next load waits for all output stores of the old slot owner.')
    else:
        d['assumptions'].append(f'{group} queries per CTA; distinct Q/P/register slots; {WINDOW+group-1} shared KV rows retained. Prefetch={prefetch}.')
    return d


def tile_qk(d, heads, chunk, group, live_queries, bk, q_slots):
    """K-strip Q ring; KV stays resident. Preserve ordered FP32 accumulation."""
    assert heads==chunk==64 and group>1 and DIM%bk==0 and bk in (64,128,256)
    assert q_slots>=1
    slots=live_queries or group; nk=DIM//bk
    old=d['templates'][0]['operations']; by={o['id']:o for o in old}; replacement={}
    def cube_id(t,j):return f't{t}_h0_qk' if j==nk-1 else f't{t}_h0_qk_k{j}'
    for t in range(group):
        prefix=f't{t}_';source=by[prefix+'load_q']; generated=[]
        for j in range(nk):
            lo=t*HEADS*DIM*2+j*bk*2
            name=prefix+f'load_q_k{j}'
            deps=[];flat=t*nk+j
            if flat>=q_slots:
                owner=flat-q_slots;deps.append(cube_id(owner//nk,owner%nk))
            if t>=slots:
                deps += [o['id'] for o in old if o['id'].startswith(f't{t-slots}_') and o['kind']=='memory' and o['access']=='write']
            generated.append(dict(id=name,kind='memory',depends=deps,allocation='Q',access='read',path='l2',
                shift=source['shift'],ranges=[[lo+r*DIM*2,lo+r*DIM*2+bk*2] for r in range(heads)]))
            stage=prefix+f'stage_q_k{j}';read=prefix+f'h0_qk_read_k{j}'
            generated.append(dict(id=stage,kind='port',depends=[name],port='TSM',bytes=heads*bk*2))
            generated.append(dict(id=read,kind='port',depends=[stage,prefix+'stage_kv'],port='TSM',bytes=(heads+WINDOW)*bk*2))
            deps=[read,prefix+'h0_qk_clear']+([cube_id(t,j-1)] if j else [])
            generated.append(dict(id=cube_id(t,j),kind='cube',depends=deps,dtype='float16',mnk=[heads,WINDOW,bk]))
        replacement[prefix+'load_q']=generated
    result=[]
    for o in old:
        if o['id'] in replacement:
            result.extend(replacement[o['id']]);continue
        if any(o['id']==f't{t}_'+s for t in range(group) for s in ('stage_q','h0_qk_read','h0_qk')):continue
        o=deepcopy(o)
        for t in range(group):o['depends']=[f't{t}_stage_q_k0' if x==f't{t}_stage_q' else x for x in o['depends']]
        result.append(o)
    d['templates'][0]['operations']=result
    tsm=q_slots*heads*bk*2+slots*heads*WINDOW*2+(WINDOW+group-1)*DIM*2
    d['cta']['tsm_bytes']=tsm;d['allocations']['shared']['bytes']=tsm
    d['assumptions']=[s for s in d['assumptions'] if 'ONE Q slot' not in s]
    d['assumptions'].append(f'Q K-axis strips: BK={bk}, {q_slots} slots. Slot for strip i is released only after Cube(i) completes; FP32 score accumulation is ordered along K. KV union remains resident.')
    return d


def main():
    p=argparse.ArgumentParser(); p.add_argument('--output',type=Path,required=True)
    p.add_argument('--heads',type=int,default=64); p.add_argument('--chunk',type=int,default=64)
    p.add_argument('--overlap',action='store_true'); p.add_argument('--columns',type=int,default=512)
    p.add_argument('--queries',type=int,default=1);p.add_argument('--prefetch',action='store_true')
    p.add_argument('--reuse-q',action='store_true')
    p.add_argument('--live-queries',type=int)
    p.add_argument('--qk-k',type=int);p.add_argument('--q-slots',type=int,default=2)
    p.add_argument('--validate-only',action='store_true'); args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    doc=query_pipeline(args.heads,args.chunk,args.overlap,args.columns,args.queries,args.prefetch,args.reuse_q,args.live_queries)
    if args.qk_k:
        assert args.reuse_q and args.prefetch
        doc=tile_qk(doc,args.heads,args.chunk,args.queries,args.live_queries,args.qk_k,args.q_slots)
    proof=audit(doc)
    profile=Profile(ROOT/'configs/ppu15/device.cfg',model='basic'); program=Program(doc,profile)
    assert not program.register_budget['capped']
    raw=json.dumps(doc,indent=2)+'\n'; (args.output/'attention.region.json').write_text(raw)
    (args.output/'device.cfg').write_bytes((ROOT/'configs/ppu15/device.cfg').read_bytes())
    meta=dict(heads=args.heads,chunk=args.chunk,overlap=args.overlap,columns=args.columns,queries=args.queries,prefetch=args.prefetch,reuse_q=args.reuse_q,live_queries=args.live_queries,qk_k=args.qk_k,q_slots=args.q_slots,
        profile_sha256=profile.sha256,dsl_sha256=hashlib.sha256(raw.encode()).hexdigest(),
        git_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_sha256={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in
            [Path(__file__).resolve(),*sorted((ROOT/'scripts').glob('gtsim_region*.py'))]},
        audit=proof,residency=program.residency,cta=doc['cta'],summary=program.summary())
    (args.output/'manifest.json').write_text(json.dumps(meta,indent=2))
    if args.validate_only: return
    start=perf_counter()
    with gzip.open(args.output/'trace.jsonl.gz','wt',encoding='utf-8') as trace:
        sim=Simulator(program,trace=lambda e:trace.write(json.dumps(e)+'\n'),trace_ctas=[0,program.ctas-1])
        report=sim.run()
    meta.update(microseconds=report['microseconds'],host_seconds=perf_counter()-start,
        cube_busy=sum(v for k,v in report['physical_service_cycles'].items() if k.endswith(':CUBE'))/
            (report['cycles']*profile.count('cu_count')))
    (args.output/'report.json').write_text(json.dumps(report,indent=2))
    (args.output/'result.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps({k:meta[k] for k in ('heads','chunk','overlap','columns','microseconds','host_seconds','cube_busy')}),flush=True)


if __name__=='__main__': main()
