"""Unmasked shared-KV attention, Q[256,64,512], distinct K/V[128,512]."""
import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'scripts'))
from gtsim_region_model import Profile,Program
from gtsim_region_runtime import Simulator

M,D,N=16384,512,128


def build(bm=64,bk=512,q_slots=1,bv=512,out_slots=1,early_v=False,ordered_pv=False,kv_stream=False,k_slots=2,v_slots=2,row_groups=1,reduce_lanes=32,preload_v=0,qk_read_window=0):
    assert M%bm==D%bk==D%bv==0 and bm%16==bk%16==bv%16==0
    nk=D//bk;nv=D//bv
    assert preload_v in (0,1) and (not preload_v or kv_stream)
    assert 0<=qk_read_window<=nk
    assert 1<=q_slots<=nk and 1<=out_slots<=nv
    # In-place FP32 score/exp/normalization; output slots reused after store.
    # 32 FP32 reduction temporaries per row, plus 32 B row state. Scores
    # remain intact while max/sum are reduced; temporary storage is not free.
    assert reduce_lanes in (1,2,4,8,16,32)
    regs=bm*N*4+out_slots*bm*bv*4+bm*(reduce_lanes*4+32)+16384
    # Q ring and P have non-overlapping lifetimes. K columns become V after QK.
    qp_bytes=max(q_slots*bm*bk*2,bm*N*2)
    tsm=qp_bytes+N*D*2
    sizes=dict(Q=M*D*2,K=N*D*2,V=N*D*2,O=M*D*4)
    alloc={k:dict(storage='global',bytes=v,slots=1,lane_stride=0) for k,v in sizes.items()}
    alloc.update(qp=dict(storage='tsm',bytes=qp_bytes,slots=1,lane_stride=0),
                 kv=dict(storage='tsm',bytes=N*D*2,slots=1,lane_stride=0),
                 reg=dict(storage='register',bytes=regs,slots=1,lane_stride=0))
    shifts={k:[bm*D*(4 if k=='O' else 2) if k in ('Q','O') else 0,0,0,0,0] for k in sizes}
    views={k:dict(allocation=k,offset=0,shape=[bm*D*(4 if k=='O' else 2) if k in ('Q','O') else sizes[k]],
                  dtype='uint8',ranges=[[0,bm*D*(4 if k=='O' else 2) if k in ('Q','O') else sizes[k]]],shift=shifts[k]) for k in sizes}
    ops=[]
    def add(name,kind,deps=(),**kw):
        ops.append(dict(id=name,kind=kind,depends=list(deps),**kw));return name
    def vec(name,op,count,deps=(),**kw):
        return add(name,'vector',deps,op=op,dtype='float32',elements=count,**kw)
    def port(name,count,deps):return add(name,'port',deps,port='TSM',bytes=count)
    def memory(name,buf,spans,deps=()):
        if buf!='O':
            command=add(name+'_aiu','copy_command',deps,commands=1);deps=[command]
        return add(name,'memory',deps,allocation=buf,access='write' if buf=='O' else 'read',
                   path='kvd' if buf=='O' else 'l2',ranges=spans,shift=shifts[buf])
    def columns(rows,first,width,bytes_per=2):
        return [[(r*D+first)*bytes_per,(r*D+first+width)*bytes_per] for r in range(rows)]
    clear=vec('score_clear','fill',bm*N)
    for j in range(nk):
        release=[f'qk_{j-q_slots}'] if j>=q_slots else []
        q=memory(f'load_q_{j}','Q',columns(bm,j*bk,bk),release)
        q=port(f'stage_q_{j}',bm*bk*2,[q])
        k=memory(f'load_k_{j}','K',columns(N,j*bk,bk))
        k=port(f'stage_k_{j}',N*bk*2,[k])
        read=port(f'qk_read_{j}',(bm+N)*bk*2,[q,k]+([f'qk_{j-qk_read_window}'] if qk_read_window and j>=qk_read_window else []))
        add(f'qk_{j}','cube',[read,clear]+([f'qk_{j-1}'] if j else []),dtype='float16',mnk=[bm,N,bk])
        v=memory(f'load_v_{j}','V',columns(N,j*bk,bk),[f'qk_{j}' if early_v else f'qk_{nk-1}'])
        port(f'stage_v_{j}',N*bk*2,[v])
    score=vec('scale','mul',bm*N,[f'qk_{nk-1}'])
    def reduce(tag,op,source):
        x=vec(tag+'_local',op,bm*(N-reduce_lanes),[source])
        for j in range(reduce_lanes.bit_length()-1):
            x=vec(tag+f'_shuffle{j}','shuffle_xor',bm*reduce_lanes,[x])
            x=vec(tag+f'_combine{j}',op,bm*reduce_lanes,[x])
        return x
    mx=reduce('max','max',score)
    sub=vec('subtract','sub',bm*N,[mx])
    exp=vec('exp','exp',bm*N,[sub]);total=reduce('sum','add',exp)
    inv=vec('reciprocal','div',bm,[total]);norm=vec('normalize','mul',bm*N,[inv,exp])
    cast=vec('cast','cast',bm*N,[norm],output_dtype='float16')
    prob=port('prob_write',bm*N*2,[cast])
    for j in range(nv):
        first=j*bv;last=first+bv
        required_v=[f'stage_v_{k}' for k in range(nk) if max(first,k*bk)<min(last,(k+1)*bk)]
        deps=[prob,*required_v]
        if j:deps.append(f'pv_read_{j-1}' if ordered_pv else f'pv_{j-1}')
        read=port(f'pv_read_{j}',(bm*N+N*bv)*2,deps)
        zero=vec(f'out_clear_{j}','fill',bm*bv,[prob]+([f'store_{j-out_slots}'] if j>=out_slots else []))
        pv=add(f'pv_{j}','cube',[read,zero],dtype='float16',mnk=[bm,bv,N])
        memory(f'store_{j}','O',columns(bm,first,bv,4),[pv])
    doc=dict(schema='gtsim.region.v2',arch='ppu15',memory_model='effective-byte-hierarchy',
        request_quantum_bytes=16384,grid=[M//bm,1,1],lanes=1,
        provenance='Synthetic unmasked MQA; Q THD FP16, separate row-major K/V LD FP16; O THD FP32',
        assumptions=['B=1,Sq=256,Hq=64,D=512,Skv=128,Hkv=1. Merge Sq and Hq into M=16384.',
            'All query rows see the same 128 KV positions. No mask, gather, sink, scale quantization, online softmax or split-K.',
            'K and V are distinct immutable inputs; global addresses are not duplicated per CTA.',
            'FP32 QK/scale/softmax; normalized probability rounded once to FP16; FP32 PV/output.',
            'In-place scores; 32 lanes per row, four local values and five butterfly steps.',
            'Q/P TSM overlay: P writes only after all QK completes. K/V column overlay: V writes only after corresponding QK consumer completes.',
            'Explicit AIU command ordering; basic model retains memory hierarchy and TSM services, no extra command cost.',
            'Cold cache, final dirty HBM drain included. No physical swizzle/lane layout certification.'],
        cta=dict(warps=8,register_bytes=regs,tsm_bytes=tsm,source='Explicit Q/P and K/V lifetime overlays; bounded output register ring'),
        allocations=alloc,views=views,
        templates=[dict(id='attention',view='O',chunks=1,execution='dag',operations=ops,evidence='Full-row softmax between two GEMMs; explicit buffer release edges')],
        phases=[dict(id='main',iterations=1,window=1,boundary_reason='All outputs complete',regions=[
            dict(id='attention',template='attention',reads=['Q','K','V'],writes=['O'],depends=[])])])
    if kv_stream:
        assert not early_v and 1<=k_slots<=nk and 1<=v_slots<=nv
        # Complete the K phase before overlaying the ring with V column tiles.
        kept=[o for o in ops if not o['id'].startswith(('load_v_','stage_v_'))]
        by={o['id']:o for o in kept}
        for j in range(k_slots,nk):by[f'load_k_{j}_aiu']['depends'].append(f'qk_{j-k_slots}')
        for j in range(nv):
            deps=([] if preload_v else [f'qk_{nk-1}'])+([f'pv_{j-v_slots}'] if j>=v_slots else [])
            name=f'load_vcol_{j}';command=name+'_aiu';stage=f'stage_vcol_{j}'
            kept.extend([dict(id=command,kind='copy_command',commands=1,depends=deps),
                dict(id=name,kind='memory',depends=[command],allocation='V',access='read',path='l2',
                     ranges=columns(N,j*bv,bv),shift=shifts['V']),
                dict(id=stage,kind='port',depends=[name],port='TSM',bytes=N*bv*2)])
            read=by[f'pv_read_{j}'];read['depends']=[x for x in read['depends'] if not x.startswith('stage_v_')]+[stage]
        kv_bytes=max(k_slots*N*bk*2,v_slots*N*bv*2)
        doc['allocations']['kv']['bytes']=kv_bytes
        doc['cta']['tsm_bytes']=qp_bytes+kv_bytes
        doc['templates'][0]['operations']=kept
        doc['assumptions'].append(f'Streaming K ring ({k_slots} strips) overlays V ring ({v_slots} output-column tiles) after ALL QK completes; each overwrite waits for old Cube consumer.')
        if preload_v:
            del doc['allocations']['kv']
            for name,size in [('k_ring',k_slots*N*bk*2),('v_ring',v_slots*N*bv*2)]:
                doc['allocations'][name]=dict(storage='tsm',bytes=size,slots=1,lane_stride=0)
            doc['cta']['tsm_bytes']=qp_bytes+k_slots*N*bk*2+v_slots*N*bv*2
            doc['assumptions'][-1]='K and V have separate charged TSM rings. V may preload before QK completes; each ring overwrite waits for its own Cube consumers.'
            doc['assumptions'][5]='Q/P TSM overlay remains group-local; K/V storage is separate, not overlaid.'
    if reduce_lanes!=32:
        doc['assumptions'][4]=f'{reduce_lanes} lanes per row, {N//reduce_lanes} local values; disjoint XOR subgroups pack {32//reduce_lanes} rows per warp; no cross-row shuffle.'
    if qk_read_window:
        doc['assumptions'].append(f'QK TSM reads are software-throttled to {qk_read_window} steps ahead of completed Cube consumers; global prefetch and hardware limits unchanged.')
    if row_groups>1:
        assert bm%row_groups==0 and (bm//row_groups)%16==0
        rows=bm//row_groups
        original=doc['templates'][0]['operations']
        split={o['id'] for o in original if o['kind'] in ('vector','cube') or
               o['id'].startswith(('qk_read_','pv_read_','store_')) or o['id']=='prob_write'}
        grouped=[]
        for old in original:
            for g in range(row_groups) if old['id'] in split else [None]:
                o=copy.deepcopy(old)
                if g is not None:o['id']=f'g{g}_'+old['id']
                o['depends']=[name for dep in old['depends'] for name in
                    ([f'g{i}_{dep}' for i in (range(row_groups) if g is None else [g])] if dep in split else [dep])]
                if g is not None:
                    if o['kind']=='vector':o['elements']//=row_groups
                    elif o['kind']=='cube':o['mnk'][0]=rows
                    elif old['id'].startswith('qk_read_'):o['bytes']=(rows+N)*bk*2
                    elif old['id'].startswith('pv_read_'):o['bytes']=(rows*N+N*bv)*2
                    elif old['id']=='prob_write':o['bytes']=rows*N*2
                    elif old['id'].startswith('store_'):o['ranges']=o['ranges'][g*rows:(g+1)*rows]
                grouped.append(o)
        doc['templates'][0]['operations']=grouped
        doc['assumptions'].append(f'{row_groups} disjoint row groups have separate score/output registers and Q/P slices; shared K/V overwrite waits for every group. K/V TSM reads are charged separately per group.')
    return doc


def audit(d):
    ops=d['templates'][0]['operations'];ctas=d['grid'][0]
    cube=sum(2*o['mnk'][0]*o['mnk'][1]*o['mnk'][2] for o in ops if o['kind']=='cube')*ctas
    assert cube==4*M*N*D
    writes=[];read_counts={k:0 for k in ('Q','K','V')}
    for cta in range(ctas):
        for o in ops:
            if o['kind']!='memory':continue
            delta=o['shift'][0]*cta
            for lo,hi in o['ranges']:
                assert 0<=lo+delta<hi+delta<=d['allocations'][o['allocation']]['bytes']
                if o['access']=='write':writes.append((lo+delta,hi+delta))
                else:read_counts[o['allocation']]+=hi-lo
    end=0
    for lo,hi in sorted(writes):assert lo==end;end=hi
    assert end==M*D*4 and read_counts==dict(Q=M*D*2,K=ctas*N*D*2,V=ctas*N*D*2)
    return dict(cube_flops=cube,output_bytes=end,requested_read_bytes=read_counts,unique_output_coverage=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    for key,default in [('bm',64),('bk',512),('q-slots',1),('bv',512),('out-slots',1)]:p.add_argument('--'+key,type=int,default=default)
    p.add_argument('--early-v',action='store_true');p.add_argument('--ordered-pv',action='store_true');p.add_argument('--validate-only',action='store_true')
    p.add_argument('--kv-stream',action='store_true');p.add_argument('--k-slots',type=int,default=2);p.add_argument('--v-slots',type=int,default=2)
    p.add_argument('--row-groups',type=int,default=1)
    p.add_argument('--reduce-lanes',type=int,default=32)
    p.add_argument('--preload-v',type=int,default=0)
    p.add_argument('--qk-read-window',type=int,default=0)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    params={k:getattr(a,k) for k in ('bm','bk','q_slots','bv','out_slots','early_v','ordered_pv','kv_stream','k_slots','v_slots')}
    if a.row_groups!=1:params['row_groups']=a.row_groups
    if a.reduce_lanes!=32:params['reduce_lanes']=a.reduce_lanes
    if a.preload_v:params['preload_v']=a.preload_v
    if a.qk_read_window:params['qk_read_window']=a.qk_read_window
    doc=build(**params);proof=audit(doc);profile=Profile(ROOT/'configs/ppu15/device.cfg',model='basic');prg=Program(doc,profile)
    assert not prg.register_budget['capped'],'Register overcommit is not an optimization'
    raw=json.dumps(doc,indent=2)+'\n';(a.output/'attention.region.json').write_text(raw,encoding='utf-8')
    (a.output/'device.cfg').write_bytes((ROOT/'configs/ppu15/device.cfg').read_bytes())
    meta=dict(parameters=params,audit=proof,cta=doc['cta'],grid=doc['grid'],residency=prg.residency,
        profile_sha256=profile.sha256,dsl_sha256=hashlib.sha256(raw.encode()).hexdigest(),
        revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        source_hashes={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in
            [Path(__file__).resolve(),*sorted((ROOT/'scripts').glob('gtsim_region*.py'))]})
    (a.output/'manifest.json').write_text(json.dumps(meta,indent=2))
    if a.validate_only:return
    begin=perf_counter()
    with gzip.open(a.output/'trace.jsonl.gz','wt') as trace:
        report=Simulator(prg,trace=lambda e:trace.write(json.dumps(e)+'\n'),trace_ctas=[0,prg.ctas-1]).run()
    meta.update(microseconds=report['microseconds'],host_seconds=perf_counter()-begin,
        cube_busy=sum(v for k,v in report['physical_service_cycles'].items() if k.endswith(':CUBE'))/39/report['cycles'])
    (a.output/'report.json').write_text(json.dumps(report,indent=2));(a.output/'result.json').write_text(json.dumps(meta,indent=2))
    print(json.dumps(dict(**params,microseconds=meta['microseconds'],cube_busy=meta['cube_busy'],host_seconds=meta['host_seconds'])),flush=True)


if __name__=='__main__':main()
