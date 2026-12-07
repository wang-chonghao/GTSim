"""Verify archived DSL regeneration and actual sampled Q/P slot reuse times."""
import gzip
import json
from pathlib import Path
from run import query_pipeline, tile_qk, stage_kv_strips, stagger_heads, order_qk_reads

HERE=Path(__file__).resolve().parent
root=HERE/'results'
summary=json.loads((root/'summary.json').read_text())
checks=[]
for m in summary['candidates']:
    case=root/m['case'];doc=json.loads((case/'attention.region.json').read_text())
    expected=query_pipeline(m['heads'],m['chunk'],m['overlap'],m['columns'],m.get('queries',1),
                            m.get('prefetch',False),m.get('reuse_q',False),m.get('live_queries'))
    if m.get('qk_k'):
        expected=tile_qk(expected,m['heads'],m['chunk'],m['queries'],m.get('live_queries'),m['qk_k'],m['q_slots'])
    if m.get('kv_strips'):expected=stage_kv_strips(expected,m['queries'],m['qk_k'])
    if m.get('head_wave'):expected=stagger_heads(expected,m['heads'],m['chunk'],m['queries'],m['qk_k'],m['q_slots'])
    if m.get('ordered_qk_reads'):expected=order_qk_reads(expected,m['heads'],m['chunk'],m['queries'],m['qk_k'])
    assert expected==doc,m['case']
    report=json.loads((case/'report.json').read_text())
    assert report['accounting']['work']['requested_bytes:write']==33554432
    timing_checks=0
    if m.get('reuse_q'):
        done={}
        ops=doc['templates'][0]['operations'];slots=m.get('live_queries') or m['queries']
        qloads={o['id']:o['depends'] for o in ops if o['kind']=='memory' and o['allocation']=='Q'}
        for line in gzip.open(case/'trace.jsonl.gz','rt'):
            e=json.loads(line);name=e.get('operation','');cta=e['cta']
            if e['event']=='operation_complete':done[cta,name]=e['cycle']
            if e['event']=='operation_ready' and name in qloads and qloads[name]:
                predecessors=qloads[name]
                assert all((cta,p) in done and done[cta,p]<=e['cycle']+1e-8 for p in predecessors)
                timing_checks+=1
        assert timing_checks==2*sum(bool(deps) for deps in qloads.values())
    checks.append(dict(case=m['case'],regenerated=True,output_bytes_verified=True,
                       sampled_reuse_timing_checks=timing_checks))
for serial,pipe in [('q2h64_serial128','q2h64_prefetch128'),('q8h64_slots2_serial128','q8h64_slots2_pv128')]:
    a=json.loads((root/serial/'attention.region.json').read_text())
    b=json.loads((root/pipe/'attention.region.json').read_text())
    assert a['cta']==b['cta'] and a['allocations']==b['allocations']
    assert [{k:v for k,v in o.items() if k!='depends'} for o in a['templates'][0]['operations']]==[
        {k:v for k,v in o.items() if k!='depends'} for o in b['templates'][0]['operations']]
(root/'structural-and-timing-audit.json').write_text(json.dumps(checks,indent=2))
print('Verified',len(checks),'frozen DSLs; paired controls; sampled reuse timing.')
