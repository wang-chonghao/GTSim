"""Address, lifetime and numeric reconstruction of the frozen MQA DSL."""
import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from run import M,N,D,audit,build


def lifetimes(doc,p):
    groups=p.get('row_groups',1)
    if groups>1:
        allops={o['id']:o for o in doc['templates'][0]['operations']}
        # A shared producer must wait for every row-group consumer before reuse.
        for j in range(D//p['bk']):
            for buf,slots in [('q',p['q_slots']),('k',p['k_slots'])]:
                if j>=slots:
                    deps=allops[f'load_{buf}_{j}_aiu']['depends']
                    assert all(f'g{g}_qk_{j-slots}' in deps for g in range(groups))
        for j in range(D//p['bv']):
            deps=allops[f'load_vcol_{j}_aiu']['depends']
            if not p.get('preload_v'):assert all(f'g{g}_qk_{D//p["bk"]-1}' in deps for g in range(groups))
            if j>=p['v_slots']:assert all(f'g{g}_pv_{j-p["v_slots"]}' in deps for g in range(groups))
        for g in range(groups):
            prefix=f'g{g}_';project=[]
            def allowed(name):return not name.startswith(tuple(f'g{i}_' for i in range(groups) if i!=g))
            for original in allops.values():
                if not allowed(original['id']):continue
                o=copy.deepcopy(original);o['id']=o['id'].removeprefix(prefix)
                o['depends']=[dep.removeprefix(prefix) for dep in o['depends'] if allowed(dep)]
                project.append(o)
            d=copy.deepcopy(doc);d['templates'][0]['operations']=project
            pp=dict(p);pp['row_groups']=1;lifetimes(d,pp)
        return dict(row_groups=groups,all_group_reuse_protected=True,group_local_lifetimes_checked=True)
    ops={o['id']:o for o in doc['templates'][0]['operations']};anc={}
    def before(name):
        if name not in anc:
            anc[name]=set(ops[name]['depends'])
            for dep in ops[name]['depends']:anc[name].update(before(dep))
        return anc[name]
    for j in range(D//p['bk']):
        if not p.get('kv_stream'):assert f'qk_{j}' in before(f'load_v_{j}')
        if p.get('kv_stream') and j>=p['k_slots']:assert f'qk_{j-p["k_slots"]}' in before(f'load_k_{j}')
        assert f'qk_{j}' in before('prob_write')
        assert f'stage_q_{j}' in before(f'qk_{j}') and f'stage_k_{j}' in before(f'qk_{j}')
        if j:assert f'qk_{j-1}' in before(f'qk_{j}')
        if j>=p['q_slots']:assert f'qk_{j-p["q_slots"]}' in before(f'load_q_{j}')
    for j in range(D//p['bv']):
        if j>=p['out_slots']:assert f'store_{j-p["out_slots"]}' in before(f'out_clear_{j}')
        if p.get('kv_stream'):
            if not p.get('preload_v'):assert f'qk_{D//p["bk"]-1}' in before(f'load_vcol_{j}')
            else:
                assert doc['allocations']['k_ring']['bytes']==p['k_slots']*N*p['bk']*2
                assert doc['allocations']['v_ring']['bytes']==p['v_slots']*N*p['bv']*2
                assert doc['cta']['tsm_bytes']==sum(v['bytes'] for v in doc['allocations'].values() if v['storage']=='tsm')
            assert f'stage_vcol_{j}' in before(f'pv_{j}')
            if j>=p['v_slots']:assert f'pv_{j-p["v_slots"]}' in before(f'load_vcol_{j}')
        else:
            for k in range(D//p['bk']):
                if max(j*p['bv'],k*p['bk'])<min((j+1)*p['bv'],(k+1)*p['bk']):
                    assert f'stage_v_{k}' in before(f'pv_{j}')
        assert 'prob_write' in before(f'pv_{j}')
    return dict(q_ring_protected=True,qp_overlay_protected=True,kv_overlay_protected=True,
                output_register_ring_protected=True,k_accumulation_ordered=True)


def reduce(x,maximum=False,lanes=32):
    a=x.reshape(len(x),lanes,N//lanes);v=a[:,:,0].copy()
    for j in range(1,N//lanes):v=np.maximum(v,a[:,:,j]) if maximum else v+a[:,:,j]
    for bit in [1<<i for i in range(lanes.bit_length()-1)]:
        w=v[:,np.arange(lanes)^bit];v=np.maximum(v,w) if maximum else v+w
    return v[:,0:1]


def main():
    p=argparse.ArgumentParser();p.add_argument('roots',nargs='+',type=Path);p.add_argument('--output',required=True,type=Path)
    p.add_argument('--cases',nargs='+');p.add_argument('--full',action='store_true');a=p.parse_args()
    rng=np.random.default_rng(704)
    inputs={k:(rng.standard_normal(shape)*.2).astype(np.float16) for k,shape in dict(Q=(M,D),K=(N,D),V=(N,D)).items()}
    assert not np.array_equal(inputs['K'],inputs['V'])
    evidence=[]
    for root in a.roots:
        for path in sorted(root.glob('*/attention.region.json')):
            if a.cases and path.parent.name not in a.cases:continue
            if not (path.parent/'result.json').exists():continue
            meta=json.loads((path.parent/'result.json').read_text());params=meta['parameters'];d=json.loads(path.read_text())
            assert build(**params)==d
            proof=audit(d);life=lifetimes(d,params);bm,bk,bv=(params[k] for k in ('bm','bk','bv'))
            ops={o['id']:o for o in d['templates'][0]['operations']}
            ctas=list(range(M//bm)) if a.full else sorted({0,M//bm//2,M//bm-1})
            max_abs=0.;count=0
            for cta in ctas:
                def load(name):
                    o=ops[name];buf=inputs[o['allocation']].ravel();delta=o['shift'][0]*cta
                    return np.concatenate([buf[(lo+delta)//2:(hi+delta)//2] for lo,hi in o['ranges']]).astype(np.float32)
                score=np.zeros((bm,N),dtype=np.float32);v=np.full((N,D),np.nan,dtype=np.float32)
                for j in range(D//bk):
                    q=load(f'load_q_{j}').reshape(bm,bk);k=load(f'load_k_{j}').reshape(N,bk)
                    groups=params.get('row_groups',1);rows=bm//groups
                    for g in range(groups):
                        sl=slice(g*rows,(g+1)*rows);score[sl]+=q[sl]@k.T
                for name,o in ops.items():
                    if o['kind']=='memory' and o['allocation']=='V':
                        for lo,hi in o['ranges']:v.ravel()[lo//2:hi//2]=inputs['V'].ravel()[lo//2:hi//2]
                assert np.isfinite(v).all()
                lanes=params.get('reduce_lanes',32)
                score*=np.float32(1/np.sqrt(D));e=np.exp(score-reduce(score,True,lanes))
                prob=(e*(np.float32(1)/reduce(e,lanes=lanes))).astype(np.float16).astype(np.float32)
                actual=np.full((bm,D),np.nan,dtype=np.float32)
                for j in range(D//bv):
                    for g in range(groups):
                        sl=slice(g*rows,(g+1)*rows)
                        x=prob[sl]@v[:,j*bv:(j+1)*bv]
                        o=ops[(f'g{g}_' if groups>1 else '')+f'store_{j}']
                        for row,(lo,hi) in enumerate(o['ranges']):actual.ravel()[lo//4:hi//4]=x[row]
                qr=inputs['Q'][cta*bm:(cta+1)*bm].astype(np.float64)
                sr=qr@inputs['K'].astype(np.float64).T/np.sqrt(D);er=np.exp(sr-sr.max(axis=1,keepdims=True))
                pr=(er/er.sum(axis=1,keepdims=True)).astype(np.float16)
                ref=pr.astype(np.float64)@inputs['V'].astype(np.float64)
                error=float(np.max(np.abs(actual-ref)));max_abs=max(max_abs,error)
                assert np.allclose(actual,ref,rtol=1e-3,atol=1e-4),(path,error)
                count+=actual.size
            # Check actual sampled event timing against declared storage-release predecessors.
            done={};timing=0
            for line in gzip.open(path.parent/'trace.jsonl.gz','rt'):
                event=json.loads(line);name=event.get('operation','');cta=event['cta']
                if event['event']=='operation_complete':done[cta,name]=event['cycle']
                if event['event']=='operation_ready':
                    for dep in ops[name]['depends']:
                        assert (cta,dep) in done and done[cta,dep]<=event['cycle']+1e-8
                    timing+=1
            evidence.append(dict(case=path.parent.name,dsl_sha256=hashlib.sha256(path.read_text().encode()).hexdigest(),
                **proof,**life,numeric_ctas=ctas,compared_elements=count,max_abs=max_abs,timing_events=timing,passed=True))
    a.output.write_text(json.dumps(dict(seed=704,input_sha256=hashlib.sha256(b''.join(v.tobytes() for v in inputs.values())).hexdigest(),
        rtol=1e-3,atol=1e-4,full_numeric=a.full,scope='DSL numeric reconstruction and symbolic lifetime proof, not device execution',cases=evidence),indent=2))
    print('Passed',len(evidence),'cases; max abs',max(e['max_abs'] for e in evidence))


if __name__=='__main__':main()
