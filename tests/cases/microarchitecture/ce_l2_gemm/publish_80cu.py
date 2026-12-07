"""Archive the completed 80-CU experiment and generate independent offline charts."""
import json,shutil,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[3]
source=ROOT/'build/ce-l2-ppu17-80cu'; dest=HERE/'results/ppu17-80cu'
completed=json.loads((source/'completed.json').read_text())
assert len(completed['tuning'])==8 and len(completed['sweep'])==10
shutil.copytree(source,dest/'runs',dirs_exist_ok=True)
inputs=[dest/'runs'/Path(x['directory']).resolve().relative_to(source) for x in completed['sweep']]
merged=dest/'capacity'; base=ROOT/'result/PPU17-80CU-CE-L2-GEMM-capacity'
cmd=[sys.executable,str(HERE/'report.py'),*map(str,inputs),'--output',str(merged),'--html',str(base.with_suffix('.html'))]
subprocess.run(cmd,check=True)
subprocess.run([sys.executable,str(HERE/'plot.py'),'--summary',str(merged/'summary.json'),'--output',str(base),
    '--reference-json',str(HERE/'results/a5-tilesim-reference.json')],check=True)
subprocess.run(cmd+['--chart-svg',str(base.with_suffix('.svg')),'--hit-chart-svg',str(base.with_name(base.name+'-hit-rate').with_suffix('.svg'))],check=True)
rows=sorted(completed['tuning'],key=lambda x:x['record']['microseconds'])
md='# PPU1.7 80 CU GEMM 寻优\n\n4096³，FP16→FP32，无 split-K，固定每 CE 1.5 MiB L2 寻优。\n\n|候选|时间 μs|Cube 平均忙率|\n|---|---:|---:|\n'
for r in rows:md+=f"|{r['candidate']['name']}|{r['record']['microseconds']:.6f}|{r['record']['cube_utilization']:.4%}|\n"
md+='\n选定实现后固定 DSL、CTA 映射与其余参数，仅改变每 CE L2 容量。旧39 CU和1.5结果未覆盖。\n'
(dest/'TUNING.md').write_text(md,encoding='utf-8')
print(json.dumps({'winner':rows[0]['candidate']['name'],'microseconds':rows[0]['record']['microseconds'],'capacities':10}))
