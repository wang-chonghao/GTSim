"""Numeric reconstruction plus global address proof for frozen DSL candidates."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from run import audit, TOKENS, HEADS, DIM, WINDOW


def buffer_audit(d, meta):
    if not meta.get('reuse_q'):return dict(scope='distinct buffers; no reuse')
    ops={o['id']:o for o in d['templates'][0]['operations']}
    ancestors={}
    def before(name):
        if name not in ancestors:
            ancestors[name]=set(ops[name]['depends'])
            for dep in ops[name]['depends']: ancestors[name].update(before(dep))
        return ancestors[name]
    h=meta['heads']; group=meta['queries'];slots=meta.get('live_queries') or group
    bk=meta.get('qk_k')
    if bk:
        qslots=meta['q_slots']; nk=DIM//bk
        assert d['cta']['tsm_bytes']==qslots*h*bk*2+slots*h*WINDOW*2+(WINDOW+group-1)*DIM*2
        assert d['cta']['register_bytes']==slots*h*(WINDOW*8+DIM*4+32)+16384
        def cube(t,j,first):return f't{t}_h{first}_qk' if j==nk-1 else f't{t}_h{first}_qk_k{j}'
        for t in range(group):
            for j in range(nk):
                load=f't{t}_load_q_k{j}';flat=t*nk+j
                cs=[cube(t,j,first) for first in range(0,h,meta['chunk'])]
                for first,c in zip(range(0,h,meta['chunk']),cs):
                    assert f't{t}_stage_q_k{j}' in before(c)
                    kvsuffix=f'_k{j}' if meta.get('kv_strips') else ''
                    assert all(f't{v}_stage_kv'+kvsuffix in before(c) for v in range(t+1))
                    if j:assert cube(t,j-1,first) in before(c)
                if flat>=qslots:
                    owner=flat-qslots
                    assert all(cube(owner//nk,owner%nk,first) in before(load) for first in range(0,h,meta['chunk']))
                if t>=slots:
                    old={n for n,o in ops.items() if n.startswith(f't{t-slots}_') and o['kind']=='memory' and o['access']=='write'}
                    assert old<=before(load) and all(old<=before(c) for c in cs)
        return dict(q_strip_slots_protected=True,k_accumulation_ordered=True,state_slots_protected=True,
                    kv_union_retained=True,tsm_bytes=d['cta']['tsm_bytes'],register_bytes=d['cta']['register_bytes'])
    assert d['cta']['tsm_bytes']==h*DIM*2+slots*h*WINDOW*2+(WINDOW+group-1)*DIM*2
    assert d['cta']['register_bytes']==slots*h*(WINDOW*8+DIM*4+32)+16384
    for t in range(group):
        for name,o in ops.items():
            if name.startswith(f't{t}_') and o['kind']=='cube' and name.endswith('_qk'):
                assert f't{t}_stage_q' in before(name)
                for j in range(t+1): assert f't{j}_stage_kv' in before(name)
        if not t:continue
        prior_qk={n for n,o in ops.items() if n.startswith(f't{t-1}_') and o['kind']=='cube' and n.endswith('_qk')}
        assert prior_qk <= before(f't{t}_load_q')
        if t>=slots:
            old_stores={n for n,o in ops.items() if n.startswith(f't{t-slots}_') and o['kind']=='memory' and o['access']=='write'}
            assert old_stores <= before(f't{t}_load_q')
            for name,o in ops.items():
                if name.startswith(f't{t}_') and o['kind'] in ('cube','vector'):
                    assert old_stores <= before(name),name
    return dict(q_slot_protected=True,probability_and_register_slots_protected=True,
                kv_union_retained=True,tsm_bytes=d['cta']['tsm_bytes'],register_bytes=d['cta']['register_bytes'])


def reduction(x, maximum=False):
    # Each lane owns four contiguous columns. Match the documented local+XOR tree.
    a=x.reshape(x.shape[0],32,4)
    v=a[:,:,0].copy()
    for j in range(1,4):
        v=np.maximum(v,a[:,:,j]) if maximum else v+a[:,:,j]
    for shift in (1,2,4,8,16):
        w=v[:,np.arange(32)^shift]
        v=np.maximum(v,w) if maximum else v+w
    return v[:,0:1]


def main():
    p=argparse.ArgumentParser();p.add_argument('roots',nargs='+',type=Path);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cases',nargs='+');p.add_argument('--all-tokens',action='store_true')
    args=p.parse_args(); rng=np.random.default_rng(704)
    q=(rng.standard_normal((TOKENS,HEADS,DIM))*.2).astype(np.float16)
    kv=(rng.standard_normal((TOKENS+WINDOW-1,DIM))*.2).astype(np.float16)
    tokens=list(range(TOKENS)) if args.all_tokens else [0,127,255]; refs={}
    # Float64 independent reference; probability cast at the same semantic location.
    for t in tokens:
        s=q[t].astype(np.float64) @ kv[t:t+WINDOW].astype(np.float64).T / np.sqrt(DIM)
        e=np.exp(s-s.max(axis=1,keepdims=True))
        prob=(e/e.sum(axis=1,keepdims=True)).astype(np.float16)
        refs[t]=prob.astype(np.float64) @ kv[t:t+WINDOW].astype(np.float64)
    rows=[]
    for root in args.roots:
        for path in sorted(root.glob('*/attention.region.json')):
            if args.cases and path.parent.name not in args.cases:continue
            if not (path.parent/'result.json').exists():continue
            d=json.loads(path.read_text()); proof=audit(d)
            meta=json.loads((path.parent/'result.json').read_text())
            buffers=buffer_audit(d,meta)
            h=meta['heads']; chunk=meta['chunk']; cols=meta['columns']
            group=meta.get('queries',1)
            ops=d['templates'][0]['operations']; memory={o['id']:o for o in ops if o['kind']=='memory'}
            max_abs=0.; compared=0
            for t in tokens:
                actual=np.full((HEADS,DIM),np.nan,dtype=np.float32)
                prefix=f't{t%group}_' if group>1 else ''
                grid_y=t//group
                for x in range(HEADS//h):
                    def load(name,buf):
                        o=memory[prefix+name]; off=o['shift'][0]*x+o['shift'][1]*grid_y
                        return np.concatenate([buf.ravel()[(lo+off)//2:(hi+off)//2] for lo,hi in o['ranges']])
                    bk=meta.get('qk_k')
                    if bk:
                        a=np.empty((h,DIM),dtype=np.float32)
                        for j in range(DIM//bk):a[:,j*bk:(j+1)*bk]=load(f'load_q_k{j}',q).reshape(h,bk)
                    else:a=load('load_q',q).reshape(h,DIM).astype(np.float32)
                    if group==1:
                        b=load('load_kv',kv).reshape(WINDOW,DIM).astype(np.float32)
                    else:
                        # Reconstruct retained TSM KV union from the actual initial+incremental reads.
                        resident=np.full((WINDOW+t%group,DIM),np.nan,dtype=np.float16)
                        for j in range(t%group+1):
                            loaders=[o for name,o in memory.items() if name==f't{j}_load_kv' or name.startswith(f't{j}_load_kv_k')]
                            for o in loaders:
                                off=o['shift'][1]*grid_y
                                for lo,hi in o['ranges']:resident.ravel()[lo//2:hi//2]=kv.ravel()[(lo+off)//2:(hi+off)//2]
                        assert np.isfinite(resident).all()
                        b=resident[t%group:t%group+WINDOW].astype(np.float32)
                    for first in range(0,h,chunk):
                        if bk:
                            score=np.zeros((chunk,WINDOW),dtype=np.float32)
                            for j in range(DIM//bk):
                                score+=a[first:first+chunk,j*bk:(j+1)*bk] @ b[:,j*bk:(j+1)*bk].T
                            score*=np.float32(1/np.sqrt(DIM))
                        else:score=(a[first:first+chunk] @ b.T)*np.float32(1/np.sqrt(DIM))
                        maximum=reduction(score,True)
                        exp=np.exp(score-maximum)
                        inv=np.float32(1)/reduction(exp)
                        prob=(exp*inv).astype(np.float16).astype(np.float32)
                        for col in range(0,DIM,cols):
                            out=prob @ b[:,col:col+cols]
                            o=memory[prefix+f'h{first}_v{col}_store']; off=o['shift'][0]*x+o['shift'][1]*grid_y-t*HEADS*DIM*4
                            for r,(lo,hi) in enumerate(o['ranges']):
                                actual.ravel()[(lo+off)//4:(hi+off)//4]=out[r]
                assert np.isfinite(actual).all()
                max_abs=max(max_abs,float(np.max(np.abs(actual-refs[t]))))
                assert np.allclose(actual,refs[t],rtol=1e-3,atol=1e-4),(path,max_abs)
                compared+=actual.size
            rows.append(dict(case=path.parent.name,dsl_sha256=hashlib.sha256(path.read_text().encode()).hexdigest(),
                file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                **proof,buffer_audit=buffers,numeric_tokens=tokens,compared_elements=compared,max_abs=max_abs,passed=True))
    args.output.write_text(json.dumps(dict(seed=704,input_sha256=hashlib.sha256(q.tobytes()+kv.tobytes()).hexdigest(),
        rtol=1e-3,atol=1e-4,scope=f'All global addresses; numeric reconstruction at {len(tokens)} tokens, all heads. Not hardware execution or ISA layout proof.',
        cases=rows),indent=2))
    print('passed',len(rows),'candidates; max abs',max(r['max_abs'] for r in rows))

if __name__=='__main__':main()
