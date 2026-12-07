# 普通 MQA Attention：PPU 1.5 手写 DSL

用于研究 Cube/Vector 配合的构造用例，独立于 cv_attention 滑动窗口实验。
Q=[256,64,512] FP16；K、V 是两个不同的 [128,512] FP16 输入，
所有 Q 行共享 K/V；没有 mask、窗口、gather、sink。
Q/O 为 THD、K/V 为 LD 行优先布局。

合并 sequence/head 得到 M=16384。QK 使用 FP32 累加，乘 1/sqrt(512)，
执行 FP32 稳定 softmax；概率一次转为 FP16，再执行 FP32 累加的 PV，
输出 [256,64,512] FP32。Cube 工作量为 4,294,967,296 FLOP。

## 结果

### 最新追加的十轮（r13–r22）

2026-12-04，按逐轮反馈完成 10 轮、17 个新候选，累计 61 个候选。
均未超过 42.509247 us，仍采用 adaptive_r10_reduce_lanes_8。
全部新候选通过结构、缓冲依赖与首/中/末 CTA 数值重建；最佳方案再次复跑一致。

| 轮次 | 唯一优化方向 | 完整仿真耗时 us |
|---|---|---|
| r13 | M=64 / 256 | 48.860866 / 48.667340 |
| r14 | PV 列分块=64 / 256 | 43.831991 / 52.797116 |
| r15 | 独立 K/V 环形缓冲，提前搬 V | 44.619848 |
| r16 | 基于 r15，仅 V 槽数降为 1 | 46.591934 |
| r17 | 回到最佳，Q 槽数=2 / 6 | 44.168233 / 45.910066 |
| r18 | QK TSM 读取领先窗口=1 / 2 | 45.990287 / 44.191450 |
| r19 | 下一 PV 读取等待上一 PV 计算完成 | 43.406747 |
| r20 | 输出寄存器槽数=1 / 3 | 45.175269 / 49.677446 |
| r21 | K 槽数=3 / 6（TSM 总量不变） | 46.510374 / 43.498562 |
| r22 | 归约 lane/行=2 / 1 | 43.494253 / 43.445873 |

r15/r16 的独立 K/V 容量全部计入，绝不在数据同时存活时继续做空间别名；
r18 只改变软件依赖，不修改任何硬件并发上限。
每轮父方案、假设、完整运行命令和结果在 results/adaptive/r*/round.json，
对应数值/依赖证据在 audit.json。变慢候选全部保留。
这些有限实验不证明全局最优；实际 lane 布局和可能的重排成本仍需编译器验证。

### 第 9–12 轮

最新：第 9–12 轮又完成 6 个候选，累计 44 个。
最佳为 adaptive_r10_reduce_lanes_8，42.509247 us，Cube 平均忙率 24.33%，
比此前最佳 44.917078 us 降低 5.36%。M128/K32/PV128 和缓冲槽数不变；
softmax 每行 8 lane、每 lane 16 个元素，一个 warp 打包 4 行，
3 轮 XOR 子组归约，临时寄存器按实际 8 lane/行计入。
归约的局部计算及 shuffle 均显式计费，没有削减 Cube 或搬运工作量。
最佳全量数值重建最大绝对误差 6.767514e-6，完整仿真复跑一致。
证据在 results/winner-replays/adaptive_r10_reduce_lanes_8。

第 9 轮将 CTA 切成两个独立查询行组：48.196955 us，不采用。
TSM 服务量由 116 MiB 升至 148 MiB，CTA0 的 g0 向量与 g1 QK
实际服务交集为 0：仅放开依赖没有形成有效错峰。
第 10 轮 16/8 lane 每行：44.132486/42.509247 us；
第 11 轮 4 lane 每行：43.874203 us，退回 8；
第 12 轮以 8 lane 为起点，K16/64：42.686925/43.038706 us，保留 K32。
这些候选均通过结构、缓冲复用依赖和采样数值检查。
lane 打包尚未验证实际编译器 fragment 布局；如需要额外重排，真实实现需另行计入。

### 历史初轮

24 个完整网格候选：基线 70.891334 us，最佳 44.917078 us，耗时降低 36.64%。
最佳 stream_m128_k32_ordered：M 分块 128，QK K 分块 32，PV 列分块 128；
Q/K 各 4 个缓冲槽，V/输出各 2 个槽，PV 输入读取保持顺序。
128 个 CTA，每 CTA 96 KiB TSM、228 KiB 寄存器，允许每 CU 驻留 2 个 CTA。
Cube 忙率为全体 39 CU 平均服务时间/完整 kernel 时间，最佳为 23.02%。

固定 configs/ppu15/device.cfg，basic 模式，冷缓存开始，包含最终脏数据 HBM 回写。
K 通过环形缓冲供 QK 消费，全部 QK 完成后同一区域用于 V；
Q/P 也复用空间，所有覆盖均保留消费完成依赖。独立 K/V 不做地址别名。
没有放宽硬件容量、带宽或算力来获得收益。

完整数据在 results/summary.json、RESULTS.md，各候选包含冻结 DSL、profile、
报告、采样 trace 和哈希。独立页面为 result/PPU15-MQA-attention-optimization.html。
保留所有变慢候选；不同子轮的名称使用前缀，避免覆盖。

## 复现

2026-12-04 后续逐轮实验：新增 8 轮、14 个候选，累计 38 个候选。
每轮只改变一个参数，根据上一轮结果再选方向；结果均未超过 44.917078 us，
因此最佳方案不变。见 results/adaptive/ROUNDS.md 和 HTML 的逐轮表。
PV 列宽、Q/K 预取深度、V/输出缓冲、M 分块和 QK K 分块均已测试。
第三轮缩小 V 缓冲后，第四轮单独缩小输出缓冲验证三 CTA 驻留，结果仍更慢。
所有新候选通过全网格结构与采样数值检查。增加驻留或预取并不自动改善性能。

单因素轮次入口（父目录须有 result.json）：

```powershell
python tests/cases/microarchitecture/mqa_attention/adaptive.py tests/cases/microarchitecture/mqa_attention/results/stream_m128_k32_ordered build/mqa-new-round bv 64 256
```

在仓库根目录执行（输出目录必须是新目录）：

```powershell
python tests/cases/microarchitecture/mqa_attention/replay.py build/mqa-replay --case adaptive_r10_reduce_lanes_8
python tests/cases/microarchitecture/mqa_attention/replay.py build/mqa-all-replay
```

run.py 支持独立修改分块/缓冲参数；sweep.py 为初轮 12 个候选入口。
replay.py 按归档参数重建全部 24 个候选。无需实卡。

## 验证

全部候选通过全网格地址、工作量、输出覆盖和缓冲生命周期检查，
并按 DSL 实际地址重建首/中/末 CTA 的数值。
最佳方案完整重建 8,388,608 个输出，相对独立参考最大绝对误差
5.999158e-6（rtol=1e-3、atol=1e-4）。完整仿真复跑 DSL 哈希及耗时一致。

```powershell
python tests/cases/microarchitecture/mqa_attention/check.py build/mqa-all-replay --cases stream_m128_k32_ordered --full --output build/mqa-full-audit.json
```

数值检查需要可用的 NumPy。本轮使用 D:/miniconda3/python.exe。
这是 DSL 数值重建，尚未在 PPU 编译执行，不代表物理 swizzle/lane 布局已验证。
采样流水仅绘制 CTA0，不代表整个网格；不同分块图的时间轴独立。
provenance 保存脚本快照和 tracked-worktree.patch；后者含实验开始前已有修改。
