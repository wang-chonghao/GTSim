"""Organize published artifacts without changing simulation data. Run after publishers."""
from pathlib import Path
import hashlib, html, json, re
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'result'
HISTORY={
 'PPU15-CE-L2-GEMM-capacity-original':'history/gemm-initial',
 'PPU15-GEMM-cube-utilization':'history/gemm-initial',
 'PPU17-GEMM-cube-utilization':'history/ppu17-39cu',
}
def move(src,dst):
 src=src.resolve();dst=dst.resolve()
 assert src.is_relative_to(R.resolve()) and dst.is_relative_to(R.resolve())
 if not src.exists():return
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists() and dst.read_bytes()!=src.read_bytes():
  raise RuntimeError(f'Different destination already exists: {dst}')
 src.replace(dst)

def main():
 for stem,folder in HISTORY.items():
  for ext in ('html','png','svg'):move(R/(stem+'.'+ext),R/folder/(stem+'.'+ext))
 for p in list(R.iterdir()):
  if p.suffix not in ('.png','.svg'):continue
  stem=p.stem
  if stem.endswith('-capacity'):stem+='-time-chart'
  elif stem.endswith('-hit-rate'):stem+='-chart'
  elif stem.endswith('-mfu'):stem+='-chart'
  elif stem.endswith('-bandwidth'):stem+='-time-chart'
  move(p,R/'figures'/(stem+p.suffix))
 # A standalone figure is not the complete report. Add visible headings and anchors.
 for name in ('PPU15-CE-L2-GEMM-capacity','PPU17-80CU-CE-L2-GEMM-capacity'):
  p=R/(name+'.html');s=p.read_text(encoding='utf-8')
  if 'id="report-navigation"' not in s:
   labels=['耗时影响','MFU','L2 读命中率'] if name.startswith('PPU15') else ['耗时影响','L2 读命中率']
   count=0
   def label(m):
    nonlocal count
    title=labels[count];count+=1
    return f'<section id="chart-{count}"><h2>{count}. {title}</h2>'+m.group(1)
   s=re.sub(r'<section>(\s*<svg\b)',label,s)
   assert count==len(labels)
   nav='<nav id="report-navigation"><a href="index.html">结果目录</a> · 完整报告：'+ ' · '.join(f'<a href="#chart-{i+1}">{t}</a>' for i,t in enumerate(labels))+' · <a href="#result-table">数据表</a></nav>'
   s=s.replace('</h1>','</h1>'+nav,1).replace('<section><table>','<section id="result-table"><h2>数据表</h2><table>',1)
   p.write_text(s,encoding='utf-8',newline='\n')
 current=[
 ('PPU 1.5 L2 容量探索（完整版）','PPU15-CE-L2-GEMM-capacity.html','39 CU；256×256×16；8级预取。含耗时、MFU、命中率三图与表格。A5 TileSim参考376.72 µs。'),
 ('PPU 1.7 L2 容量探索（80 CU，暂停）','PPU17-80CU-CE-L2-GEMM-capacity.html','80 CU/20 CE；256×256×32；4级预取。容量扫描仍用359.168 µs基线，不是最新单点候选358.133 µs。'),
 ('PPU 1.7 LLC 带宽敏感性（80 CU）','PPU17-80CU-GEMM-LLC-bandwidth.html','只改变LLC共享带宽的实验，不能当作实测硬件参数。'),
 ]
 comparison=[
 ('DeepSeek V4.1 耗时总表','DeepSeek-V4.1-PPU15-tile-time-comparison.html','包含1.5实卡、历史预测、ISSUE16修正和1.7优化；其中1.7历史配置不是本轮80 CU GEMM配置。'),
 ('DeepSeek V4.1 第二入口','DeepSeek-V4.1-PPU17-tile-time-comparison.html','保留原链接；优先使用上面的耗时总表，不把文件名中的1.7理解为新80 CU结果。'),
 ('DeepSeek V4.1 PPU1.5 历史流水','DeepSeek-V4.1-PPU15-tile-traces.html','历史流水；不对应ISSUE16后的全部修正和优化。'),
 ('DeepSeek V4.1 PPU1.7 历史流水','DeepSeek-V4.1-PPU17-tile-traces.html','历史流水与历史硬件配置，非80 CU结果。'),
 ('公开算子：流水与实测对照','PPU15-GTSim-vs-Hardware.html','warp/tile/手写DSL历史对照，与DeepSeek独立49用例表分开。'),
 ('公开算子：耗时汇总','PPU15-GTSim-time-comparison.html','上述公开算子的汇总表。'),
 ]
 attention=[
 ('普通 MQA 探索','PPU15-MQA-attention-optimization.html','Q=[256,64,512]，共享K/V=[128,512]。独立构造用例，不是新NPU对齐case。'),
 ('滑动窗口 CV 探索','PPU15-CV-attention-optimization.html','早期滑动窗口用例；与普通MQA及新NPU对齐case不同，不能直接横比。'),
 ]
 archived=[
 ('PPU1.5 原始L2扫描','history/gemm-initial/PPU15-CE-L2-GEMM-capacity-original.html','已被当前优化实现替代，仅用于追溯。'),
 ('PPU1.5 首轮Cube寻优','history/gemm-initial/PPU15-GEMM-cube-utilization.html','首轮最优404.533 µs；后续402.500 µs已纳入当前L2扫描。'),
 ('PPU1.7 旧39 CU寻优','history/ppu17-39cu/PPU17-GEMM-cube-utilization.html','旧39 CU配置，已被80 CU架构探索替代。'),
 ]
 groups=[('当前微架构实验',current),('算子对照（保留原有证据口径）',comparison),('Attention 独立探索',attention),('历史归档',archived)]
 md=['# GTSim 结果目录','','先打开 [结果导航](index.html)。HTML 是完整离线报告；`figures/` 下 PNG/SVG 仅为单张图，不是第二份同名实验。','','整理日期：2026-12-07。仅分类、改名和增加导航，没有重跑或更改仿真数值。']
 parts=['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GTSim 结果目录</title><style>body{font:16px system-ui;max-width:1050px;margin:40px auto;padding:0 24px;color:#203040;background:#f5f7fa}section{background:white;padding:24px;border-radius:12px;margin:20px 0}li{margin:18px 0}small{display:block;color:#526477;line-height:1.7}a{color:#1766a4}h1{font-size:28px}</style><h1>GTSim 结果目录</h1><p>HTML 为完整离线报告；figures/ 里的 PNG/SVG 仅为单张图。整理日期：2026-12-07。</p>']
 for title,rows in groups:
  md+=['','## '+title,''];parts+=['<section><h2>'+title+'</h2><ul>']
  for label,path,note in rows:
   assert (R/path).is_file(),path
   md.append(f'- [{label}]({path})：{note}')
   parts.append(f'<li><a href="{path}">{html.escape(label)}</a><small>{html.escape(note)}</small></li>')
  parts+=['</ul></section>']
 md+=['','## 附属文件','','- `figures/`：单张图片，只作导出/插图。','- `*-tile-data/`、JSON：报告证据与数据，不是独立实验入口。','- `history/issue16-before/`：ISSUE16修正前快照。','- 重生成报告后运行 `python scripts/organize_results.py`，防止图片和旧入口重新散落根目录。','- GitHub 文件预览不等于完整 HTML 渲染；下载 HTML 用浏览器打开。图表内嵌，可离线查看。']
 (R/'README.md').write_text('\n'.join(md)+'\n',encoding='utf-8',newline='\n')
 (R/'index.html').write_text(''.join(parts)+'</html>',encoding='utf-8',newline='\n')
 (R/'figures/README.md').write_text('# 单张图片\n\n这些 PNG/SVG 仅是插图，不是完整报告。请从 [结果目录](../README.md) 打开 HTML。\n\n- `*-time-chart`：耗时图\n- `*-mfu-chart`：MFU图\n- `*-hit-rate-chart`：L2命中率图\n',encoding='utf-8')
 (R/'history/README.md').write_text('# 历史结果\n\n这里的结果用于追溯，不作为当前推荐结果。\n\n- `gemm-initial/`：PPU1.5早期实现与首轮寻优。\n- `ppu17-39cu/`：被80 CU探索替代的旧配置。\n- `issue16-before/`：修正前数据快照。\n\n[返回当前结果](../README.md)\n',encoding='utf-8')
 print('Organized results; preserved all report data.')
if __name__=='__main__':main()
