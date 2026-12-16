"""Archive full-grid candidates and render the independent MQA comparison page."""
import gzip
import hashlib
import html
import json
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]


def timeline(path):
    events=[json.loads(s) for s in gzip.open(path,'rt')]
    events=[e for e in events if e['event']=='service' and e['cta']==0]
    lanes=sorted({r for e in events for r in e['work_cycles']});end=max(e['end'] for e in events)
    svg=[f'<svg viewBox="0 0 1280 {len(lanes)*28+50}">']
    for i,lane in enumerate(lanes):
        y=30+i*28;svg.append(f'<text x="0" y="{y+13}" font-size="12">{html.escape(lane)}</text>')
        for e in events:
            if lane not in e['work_cycles']:continue
            x=180+1050*e['cycle']/end;w=max(.3,1050*(e['end']-e['cycle'])/end)
            tip=html.escape(f"{e['stage']}: {e['cycle']/1300:.3f}–{e['end']/1300:.3f} us; service={e['work_cycles'][lane]:.3f} cycles")
            color='#b56823' if 'CUBE' in lane else '#386ba2' if 'TSM' in lane else '#52977a'
            svg.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="18" fill="{color}"><title>{tip}</title></rect>')
    for t in range(6):svg.append(f'<text x="{180+1050*t/5}" y="16" font-size="12">{end*t/5/1300:.2f} μs</text>')
    return ''.join(svg)+'</svg>'


def main():
    source=ROOT/'build/mqa-attention';out=HERE/'results';out.mkdir(exist_ok=True)
    audit=json.loads((source/'numeric-audit.json').read_text());valid={r['dsl_sha256'] for r in audit['cases'] if r['passed']}
    rounds=sorted((source/'adaptive').glob('r[0-9]*'),key=lambda p:int(p.name[1:]))
    for rd in rounds:
        evidence=json.loads((rd/'audit.json').read_text())
        valid.update(r['dsl_sha256'] for r in evidence['cases'] if r['passed'])
    rows=[]
    for folder in ['runs','round2','stream',*[str(rd.relative_to(source)) for rd in rounds]]:
        for p in sorted((source/folder).iterdir()):
            if not p.is_dir() or not (p/'result.json').exists():continue
            r=json.loads((p/'result.json').read_text());r['case']=p.name if folder=='runs' else folder.replace('\\','_').replace('/','_')+'_'+p.name
            assert r['dsl_sha256'] in valid
            assert r['audit']['cube_flops']==4294967296
            shutil.copytree(p,out/r['case'],dirs_exist_ok=True);rows.append(r)
    assert len({r['case'] for r in rows})==len(rows)
    winner=min(rows,key=lambda x:x['microseconds']);base=next(x for x in rows if x['case']=='baseline')
    replay_path=next(p for p in (source/'verify').glob('*/result.json') if json.loads(p.read_text())['dsl_sha256']==winner['dsl_sha256'])
    replay=json.loads(replay_path.read_text())
    assert replay['dsl_sha256']==winner['dsl_sha256'] and replay['microseconds']==winner['microseconds']
    assert len({r['profile_sha256'] for r in rows})==1
    assert len({json.dumps({k:v for k,v in r['source_hashes'].items() if k.startswith('scripts')},sort_keys=True) for r in rows})==1
    for verification in (source/'verify').glob('*/result.json'):
        shutil.copytree(verification.parent,out/'verification'/verification.parent.name,dirs_exist_ok=True)
    replay_dest=out/'winner-replays'/winner['case']
    shutil.copytree(replay_path.parent,replay_dest,dirs_exist_ok=True)
    full_path=next(p for p in [source/'full-numeric.json',*sorted((source/'adaptive').glob('full-numeric*.json'))]
        if any(r['dsl_sha256']==winner['dsl_sha256'] and r['passed'] and r['compared_elements']==8388608 for r in json.loads(p.read_text())['cases']))
    shutil.copy2(full_path,replay_dest/'full-numeric.json')
    for name in ('numeric-audit.json','full-numeric.json'):shutil.copy2(source/name,out/name)
    for rd in rounds:
        receipt=out/'adaptive'/rd.name;receipt.mkdir(parents=True,exist_ok=True)
        for name in ('round.json','audit.json'):shutil.copy2(rd/name,receipt/name)
    reduction=100*(1-winner['microseconds']/base['microseconds'])
    summary=dict(shape=dict(Q=[256,64,512],K=[128,512],V=[128,512],O=[256,64,512]),
        layout='Q/O THD, K/V LD row-major; K and V are distinct',mask='none',model='basic',
        winner=winner['case'],baseline='baseline',reduction_percent=reduction,replay_exact=True,
        winner_evidence=str(replay_dest.relative_to(out)),candidates=rows)
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    titles=['方案','M 分块','QK K 分块','PV 列分块','归约 lane/行','行分组','每 CU 驻留','耗时 μs','Cube 忙率']
    table=[];md='| '+' | '.join(titles)+' |\n|'+'---|'*len(titles)+'\n'
    for r in sorted(rows,key=lambda x:x['microseconds']):
        p=r['parameters'];values=[r['case'],str(p['bm']),str(p['bk']),str(p['bv']),str(p.get('reduce_lanes',32)),str(p.get('row_groups',1)),
            str(r['residency']),f"{r['microseconds']:.3f}",f"{r['cube_busy']*100:.2f}%"]
        table.append('<tr>'+''.join('<td>'+html.escape(v)+'</td>' for v in values)+'</tr>');md+='| '+' | '.join(values)+' |\n'
    intro=f"基线 {base['microseconds']:.3f} μs → 最佳 {winner['microseconds']:.3f} μs，耗时降低 {reduction:.2f}%。{len(rows)} 个完整网格候选；硬件参数不变。"
    (out/'RESULTS.md').write_text('# PPU15 普通 MQA Attention\n\n'+intro+'\n\n'+md+'\n最佳完整复跑一致，全量数值重建通过。不是官方算子的实测结果。\n',encoding='utf-8')
    body='<h1>PPU 1.5：无 mask 共享 KV Attention</h1><p>'+intro+'</p>'
    body+='<p>Q=[256,64,512] FP16；独立 K、V=[128,512] FP16；O=[256,64,512] FP32。合并 sequence/head：M=16384。QK/softmax FP32，概率转 FP16，PV/输出 FP32。没有滑动窗口、gather、sink 或量化 scale。</p>'
    body+='<p>每个候选均为完整冷缓存启动，包含最终脏数据 HBM 回写；Cube 忙率为全体 39 CU 平均服务时长/完整耗时。</p><table><thead><tr>'+''.join('<th>'+t+'</th>' for t in titles)+'</tr></thead><tbody>'+''.join(table)+'</tbody></table>'
    if rounds:
        body+='<h2>逐轮单因素实验</h2><p>每轮结果返回后才选择下一方向。父方案记录在回执中；变慢的候选也全部保留。</p><table><tr><th>轮次</th><th>唯一变化因素</th><th>父方案耗时 μs</th><th>候选结果 μs</th></tr>'
        notes=['# MQA 逐轮优化记录','', '硬件及算子契约固定。父方案、生成命令、DSL 哈希和回执均保留。','']
        for rd in rounds:
            rr=json.loads((rd/'round.json').read_text())
            values='; '.join(c['case']+': '+str(round(c['us'],6)) if 'us' in c else c['case']+': failed' for c in rr['candidates'])
            body+='<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in (rd.name,rr['factor'],round(rr['control_us'],6),values))+'</tr>'
            notes.extend([f"## {rd.name}: {rr['factor']}",f"父方案：{rr['parent']} ({rr['control_us']:.6f} us)",rr.get('hypothesis',''),values,''])
        body+='</table>'
        (out/'adaptive/ROUNDS.md').write_text('\n'.join(notes),encoding='utf-8')
    body+='<p>下图采样 CTA0。不同 M 分块的 CTA 工作量不同，横轴独立，不能把单 CTA 时间当作全网格时间；悬停查看服务操作与周期。</p>'
    for name in ('baseline','m128_ordered',winner['case']):body+='<h2>'+name+'</h2>'+timeline(out/name/'trace.jsonl.gz')
    body+='<p>所有候选通过地址/缓冲生命周期检查及首、中、末 CTA 数值重建；最佳覆盖全部 8,388,608 个输出元素。未在 PPU 编译执行，物理 swizzle/lane 布局未验证。源码与回执位于 tests/cases/microarchitecture/mqa_attention。</p>'
    page='<!doctype html><html lang="zh"><meta charset="utf-8"><title>PPU15 MQA Attention</title><style>body{font:16px system-ui;max-width:1280px;margin:30px auto;padding:0 20px;color:#253449}table{border-collapse:collapse;width:100%}th,td{padding:8px;border-bottom:1px solid #ddd;text-align:right}th:first-child,td:first-child{text-align:left}svg{width:100%;background:#f6f8fb}p{line-height:1.7}</style>'+body+'</html>'
    (ROOT/'result/PPU15-MQA-attention-optimization.html').write_text(page,encoding='utf-8')
    provenance=out/'provenance';provenance.mkdir(exist_ok=True)
    previous=list(provenance.glob('*.py'))
    if previous:
        fingerprint=hashlib.sha256(b''.join(f.read_bytes() for f in sorted(previous))).hexdigest()[:16]
        snapshot=provenance/'revisions'/fingerprint;snapshot.mkdir(parents=True,exist_ok=True)
        for f in previous:shutil.copy2(f,snapshot/f.name)
    hashes={}
    for f in HERE.glob('*.py'):
        shutil.copy2(f,provenance/f.name);hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    (provenance/'tracked-worktree.patch').write_bytes(subprocess.check_output(['git','diff','--binary','HEAD'],cwd=ROOT))
    (provenance/'sources.json').write_text(json.dumps(dict(hashes=hashes,note='Tracked patch includes existing worktree changes; simulator/profile unchanged by this experiment.'),indent=2))
    print(json.dumps(dict(candidates=len(rows),winner=winner['case'],us=winner['microseconds'],reduction_percent=reduction)))


if __name__=='__main__':main()
