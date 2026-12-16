"""Archive completed runs and render an offline summary with sampled service timelines."""
import gzip
import argparse
import html
import json
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]


def timeline(path):
    events=[json.loads(s) for s in gzip.open(path,'rt')]
    events=[e for e in events if e['event']=='service' and e['cta']==0]
    lanes=sorted({r for e in events for r in e['work_cycles']})
    end=max(e['end'] for e in events); width=1050
    s=[f'<svg viewBox="0 0 1280 {len(lanes)*28+50}" role="img">']
    for i,lane in enumerate(lanes):
        y=30+i*28
        s.append(f'<text x="0" y="{y+13}" font-size="12">{html.escape(lane)}</text>')
        for e in events:
            if lane not in e['work_cycles']:continue
            x=180+width*e['cycle']/end; w=max(.3,width*(e['end']-e['cycle'])/end)
            color='#b56823' if 'CUBE' in lane else '#386ba2' if 'TSM' in lane else '#52977a'
            tip=html.escape(f"{e['stage']}: {e['cycle']/1300:.3f}–{e['end']/1300:.3f} us; service {e['work_cycles'][lane]:.2f} cycles")
            s.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="18" fill="{color}"><title>{tip}</title></rect>')
    for t in range(6):
        x=180+width*t/5
        s.append(f'<text x="{x}" y="16" font-size="12">{end*t/5/1300:.2f} μs</text>')
    return ''.join(s)+'</svg>'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--extra-root',action='append',default=[])
    parser.add_argument('--replay',default='verify/winner')
    parser.add_argument('--audit',default='numeric-audit.json')
    parser.add_argument('--full-audit')
    parser.add_argument('--round-label',default='round2')
    args=parser.parse_args()
    base=ROOT/'build/cv-attention'; out=HERE/'results';out.mkdir(exist_ok=True)
    if args.extra_root and (out/'summary.json').exists() and not (out/'round1-summary.json').exists():
        shutil.copy2(out/'summary.json',out/'round1-summary.json')
        shutil.copy2(out/'RESULTS.md',out/'ROUND1.md')
    previous=int(args.round_label.removeprefix('round'))-1
    if previous>=2 and not (out/f'round{previous}-summary.json').exists():
        shutil.copy2(out/'summary.json',out/f'round{previous}-summary.json')
        shutil.copy2(out/'RESULTS.md',out/f'ROUND{previous}.md')
    rows=[]
    for folder in ['sweep','round2','prefetch',*args.extra_root]:
        for src in sorted((base/folder).iterdir()):
            if not src.is_dir() or not (src/'result.json').exists():continue
            r=json.loads((src/'result.json').read_text());r['case']=src.name
            shutil.copytree(src,out/src.name,dirs_exist_ok=True)
            rows.append(r)
    replay_name='winner-replay-'+args.round_label if args.extra_root else 'winner-replay'
    shutil.copytree(base/args.replay,out/replay_name,dirs_exist_ok=True)
    shutil.copy2(base/args.audit,out/'numeric-audit.json')
    if args.full_audit:
        if previous>=2 and (out/'winner-full-numeric.json').exists() and not (out/f'round{previous}-full-numeric.json').exists():
            shutil.copy2(out/'winner-full-numeric.json',out/f'round{previous}-full-numeric.json')
        shutil.copy2(base/args.full_audit,out/'winner-full-numeric.json')
    winner=min(rows,key=lambda r:r['microseconds']);control=next(r for r in rows if r['case']=='baseline')
    replay=json.loads((out/replay_name/'result.json').read_text())
    assert winner['microseconds']==replay['microseconds'] and winner['dsl_sha256']==replay['dsl_sha256']
    assert len({r['profile_sha256'] for r in rows})==1
    assert all(r['audit']['cube_flops']==4294967296 for r in rows)
    proof=json.loads((out/'numeric-audit.json').read_text())
    valid={r['dsl_sha256'] for r in proof['cases'] if r['passed']}
    assert all(r['dsl_sha256'] in valid for r in rows)
    gain=100*(1-winner['microseconds']/control['microseconds'])
    summary=dict(baseline=control['case'],winner=winner['case'],reduction_percent=gain,
                 replay_exact=True,candidates=rows,host_seconds=sum(r['host_seconds'] for r in rows))
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    table='| Candidate | μs | Cube busy | TSM KiB/CTA | Registers KiB/CTA |\n|---|---:|---:|---:|---:|\n'
    trs=[]
    for r in sorted(rows,key=lambda x:x['microseconds']):
        fields=[r['case'],f"{r['microseconds']:.3f}",f"{100*r['cube_busy']:.2f}%",
                f"{r['cta']['tsm_bytes']/1024:.1f}",f"{r['cta']['register_bytes']/1024:.1f}"]
        table+='| '+' | '.join(fields)+' |\n'
        trs.append('<tr>'+''.join('<td>'+html.escape(x)+'</td>' for x in fields)+'</tr>')
    intro=(f"256 query tokens; 64 heads; head dimension 512; rolling window 128. "
           f"FP16 Q/KV/probability; FP32 scores, softmax and output. K and V alias. "
           f"Best {winner['microseconds']:.3f} μs vs {control['microseconds']:.3f} μs; {gain:.2f}% shorter. "
           "PPU15 profile unchanged, cold caches, full grid and final HBM writeback included.")
    (out/'RESULTS.md').write_text('# PPU15 CV attention DSL tuning\n\n'+intro+'\n\n'+table+
        f'\n{len(rows)} candidates; winner replay identical. Full address coverage and 3-token numerical reconstruction pass. '
        + ('Winner additionally passes all 256 tokens / 8,388,608 output elements. ' if args.full_audit else '') +
        'Not compiled or run on a PPU. See ../README.md for the model and input contract.\n',encoding='utf-8')
    body=f'<h1>PPU 1.5 Attention：现有架构 DSL 优化</h1><p>{intro}</p>'
    body+='<p>包含独立缓冲预取、Q 缓冲复用、概率/寄存器双槽滚动流水，以及 QK 的 K 轴分块与 Q 多槽预取。每个方案均保留完整计算及搬运；没有修改硬件参数。</p>'
    body+='<table><thead><tr><th>方案</th><th>完整耗时 μs</th><th>平均 Cube 忙率</th><th>TSM KiB/CTA</th><th>寄存器 KiB/CTA</th></tr></thead><tbody>'+''.join(trs)+'</tbody></table>'
    body+='<p>下图只采样物理 CTA 0 的资源服务区间，不代表全卡总时间。不同方案每 CTA 的 token 数不同，各图横轴独立；共享资源区间宽度包含带宽竞争。悬停显示操作与实际服务周期。</p>'
    names=('baseline','pv128','q8h64_slots2_serial128',winner['case']) if args.extra_root else ('baseline',winner['case'],'q2h32_serial','q2h32_prefetch')
    if args.round_label=='round3':names=('baseline','pv128','q8h64_slots2_pv128',winner['case'])
    if args.round_label=='round4':names=('k64_s4',winner['case'],'kvstrip_h32_s8','head32_wave_ordered')
    for name in names:
        body+=f'<h2>{name}</h2>'+timeline(out/name/'trace.jsonl.gz')
    body+='<p>模型配置及回执：tests/cases/microarchitecture/cv_attention/results。所有候选数值校验覆盖首、中、末 token 的全部 head；全网格地址已核验。'+('最佳方案另通过全部 256 token 的数值校验。' if args.full_audit else '')+'尚无 PPU 汇编或实卡验证。</p>'
    page='<!doctype html><html lang="zh"><meta charset="utf-8"><title>PPU15 CV Attention</title><style>body{font:16px system-ui;max-width:1280px;margin:30px auto;padding:0 20px;color:#253449}table{border-collapse:collapse;width:100%}th,td{padding:9px;border-bottom:1px solid #ddd;text-align:right}th:first-child,td:first-child{text-align:left}svg{width:100%;background:#f6f8fb}p{line-height:1.7}</style>'+body+'</html>'
    (ROOT/'result/PPU15-CV-attention-optimization.html').write_text(page,encoding='utf-8')
    print(json.dumps(dict(candidates=len(rows),winner=winner['case'],reduction_percent=gain,host_seconds=summary['host_seconds'])))


if __name__=='__main__':main()
