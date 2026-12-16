"""Publish the one-factor LLC bandwidth diagnostic, preserving all receipts."""
import json,shutil,html
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
source=ROOT/'build/ce-l2-ppu17-80cu-llc-bandwidth';dest=HERE/'results/ppu17-80cu-llc-bandwidth'
data=json.loads((source/'completed.json').read_text());shutil.copytree(source,dest,dirs_exist_ok=True)
rows=sorted(data['rows'],key=lambda r:r['tbps']);control=next(r for r in rows if r['rate_bytes_per_cycle']==2048)
plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei','DejaVu Sans'];plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(11,6),layout='constrained');x=[r['rate_bytes_per_cycle']/2048 for r in rows]
ax.plot(x,[r['microseconds'] for r in rows],'-o',color='#2266aa',label='GEMM 耗时')
ax.set_xscale('log',base=2);ax.set_xticks(x,[f'{v:g}×' for v in x]);ax.set_xlabel('全卡 LLC/Fabric 带宽倍率（1× = 2.6624 TB/s，读写共享）');ax.set_ylabel('GEMM 耗时（μs）');ax.grid(alpha=.25)
for xx,r in zip(x,rows):ax.annotate(f"{r['microseconds']:.2f}",(xx,r['microseconds']),xytext=(0,10),textcoords='offset points',ha='center')
ax.set_title('PPU1.7 · 80 CU：固定实现，仅改变 LLC 带宽\n4096³ FP16→FP32 · 每 CE L2 1.5 MiB · HBM 6 TB/s')
base=ROOT/'result/PPU17-80CU-GEMM-LLC-bandwidth'
for ext in ('png','svg'):fig.savefig(base.with_suffix('.'+ext),dpi=160)
plt.close(fig)
head=['LLC倍率','LLC TB/s','耗时 μs','较原值加速比','Cube平均忙率','L2命中率','LLC读取 MiB','HBM读取 MiB']
table=[];md='|'+ '|'.join(head)+'|\n|'+'---|'*len(head)+'\n'
for r in rows:
    values=[f"{r['rate_bytes_per_cycle']/2048:g}×",f"{r['tbps']:.4f}",f"{r['microseconds']:.3f}",f"{control['microseconds']/r['microseconds']:.3f}×",f"{r['cube_utilization']:.2%}",f"{r['l2_read_hit_rate']:.2%}",f"{r['llc_read_bytes']/2**20:.2f}",f"{r['hbm_read_bytes']/2**20:.2f}"]
    table.append('<tr>'+''.join('<td>'+v+'</td>' for v in values)+'</tr>');md+='|'+'|'.join(values)+'|\n'
scope='固定256×256×32、四级TSM/寄存器预取、256 CTA、原CTA映射、全部容量和延迟，只改全卡LLC读写共享带宽。每CE返回上限256 B/cycle、HBM 6 TB/s和TSM 128 B/cycle/CU保持不变。各点冷启动，包含最终回写。'
(dest/'RESULTS.md').write_text('# LLC带宽敏感性\n\n'+scope+'\n\n'+md+'\n1×点与此前报告的时间、缓存、服务、工作量及事件数完全一致。高倍率为诊断假设，默认配置未修改。\n',encoding='utf-8')
svg=base.with_suffix('.svg').read_text(encoding='utf-8');svg=svg[svg.index('<svg'):]
page='<!doctype html><html lang="zh"><meta charset="utf-8"><title>PPU17 80CU LLC 带宽诊断</title><style>body{font:16px system-ui;max-width:1200px;margin:30px auto;padding:20px}svg{width:100%;height:auto}table{border-collapse:collapse;width:100%}td,th{padding:10px;text-align:right;border-bottom:1px solid #ddd}p{line-height:1.7}</style><h1>PPU1.7：LLC/Fabric 带宽敏感性实验</h1><p>'+scope+'</p>'+svg+'<table><tr>'+''.join('<th>'+h+'</th>' for h in head)+'</tr>'+''.join(table)+'</table><p>1×为完整复跑对照。提高带宽也可能改变缓存填充完成顺序和后续命中，因此逐点保留实际流量。高倍率只用于定位剩余限制，不作为实卡规格。默认参数与原容量探索结果均未改动。</p></html>'
base.with_suffix('.html').write_text(page,encoding='utf-8');print(json.dumps({'points':len(rows),'output':str(base)}))
