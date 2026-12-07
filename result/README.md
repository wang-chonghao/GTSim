# GTSim 结果目录

先打开 [结果导航](index.html)。HTML 是完整离线报告；`figures/` 下 PNG/SVG 仅为单张图，不是第二份同名实验。

整理日期：2026-12-07。仅分类、改名和增加导航，没有重跑或更改仿真数值。

## 当前微架构实验

- [PPU 1.5 L2 容量探索（完整版）](PPU15-CE-L2-GEMM-capacity.html)：39 CU；256×256×16；8级预取。含耗时、MFU、命中率三图与表格。A5 TileSim参考376.72 µs。
- [PPU 1.7 L2 容量探索（80 CU，暂停）](PPU17-80CU-CE-L2-GEMM-capacity.html)：80 CU/20 CE；256×256×32；4级预取。容量扫描仍用359.168 µs基线，不是最新单点候选358.133 µs。
- [PPU 1.7 LLC 带宽敏感性（80 CU）](PPU17-80CU-GEMM-LLC-bandwidth.html)：只改变LLC共享带宽的实验，不能当作实测硬件参数。

## 算子对照（保留原有证据口径）

- [DeepSeek V4.1 耗时总表](DeepSeek-V4.1-PPU15-tile-time-comparison.html)：包含1.5实卡、历史预测、ISSUE16修正和1.7优化；其中1.7历史配置不是本轮80 CU GEMM配置。
- [DeepSeek V4.1 第二入口](DeepSeek-V4.1-PPU17-tile-time-comparison.html)：保留原链接；优先使用上面的耗时总表，不把文件名中的1.7理解为新80 CU结果。
- [DeepSeek V4.1 PPU1.5 历史流水](DeepSeek-V4.1-PPU15-tile-traces.html)：历史流水；不对应ISSUE16后的全部修正和优化。
- [DeepSeek V4.1 PPU1.7 历史流水](DeepSeek-V4.1-PPU17-tile-traces.html)：历史流水与历史硬件配置，非80 CU结果。
- [公开算子：流水与实测对照](PPU15-GTSim-vs-Hardware.html)：warp/tile/手写DSL历史对照，与DeepSeek独立49用例表分开。
- [公开算子：耗时汇总](PPU15-GTSim-time-comparison.html)：上述公开算子的汇总表。

## Attention 独立探索

- [普通 MQA 探索](PPU15-MQA-attention-optimization.html)：Q=[256,64,512]，共享K/V=[128,512]。独立构造用例，不是新NPU对齐case。
- [滑动窗口 CV 探索](PPU15-CV-attention-optimization.html)：早期滑动窗口用例；与普通MQA及新NPU对齐case不同，不能直接横比。

## 历史归档

- [PPU1.5 原始L2扫描](history/gemm-initial/PPU15-CE-L2-GEMM-capacity-original.html)：已被当前优化实现替代，仅用于追溯。
- [PPU1.5 首轮Cube寻优](history/gemm-initial/PPU15-GEMM-cube-utilization.html)：首轮最优404.533 µs；后续402.500 µs已纳入当前L2扫描。
- [PPU1.7 旧39 CU寻优](history/ppu17-39cu/PPU17-GEMM-cube-utilization.html)：旧39 CU配置，已被80 CU架构探索替代。

## 附属文件

- `figures/`：单张图片，只作导出/插图。
- `*-tile-data/`、JSON：报告证据与数据，不是独立实验入口。
- `history/issue16-before/`：ISSUE16修正前快照。
- 重生成报告后运行 `python scripts/organize_results.py`，防止图片和旧入口重新散落根目录。
- GitHub 文件预览不等于完整 HTML 渲染；下载 HTML 用浏览器打开。图表内嵌，可离线查看。
