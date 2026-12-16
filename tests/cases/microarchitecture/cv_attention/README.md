# PPU 1.5：窗口 Attention 的 C/V 基线与 DSL 寻优

这是手写 DSL 架构实验，不是官方 kernel 原样复现。模型维度来自
`../../deepseek_v41/batch_20261202/source/config.json`：64 heads、512 head_dim、128 window_size。
256 个 query token 是实验选择。使用当前 PPU1.5 basic profile；没有修改硬件参数，也没有引入 C/V 分离惩罚。

## 固定计算契约

- Q `[256,64,512]` FP16；共享 latent KV `[383,512]` FP16。K/V 使用同一份数据和地址。
- query t 对应绝对位置 127+t，使用连续 KV 行 `[t,t+128)`，每行都是有效历史/当前位置。
- QK：`[64,512] × [512,128] → [64,128]` FP32；乘 `1/sqrt(512)`。
- 完整 128 列稳定 softmax：FP32 max/sub/exp/sum，计算每行倒数后乘回。
- 概率转换一次到 FP16，经 TSM 送给 PV；PV FP32 累加并直接输出 FP32。
- 不包含 gather、sink、量化 scale、online softmax、split-K 或额外输出转换。
- Cube 有效计算总量 4,294,967,296 FLOP；Q 唯一数据 16 MiB、KV 唯一数据 383 KiB、输出 32 MiB。
- 32 lanes/row，每 lane 四个元素：3 次局部归约及 5 步 XOR butterfly。保留 SHFL 和 VALU 工作。

QK→Vector 的 FP32 结果留在寄存器；Vector→PV 仍有概率 TSM 写入和 Cube 读取。
Q/KV 初次搬运经过现有 L2/LLC/HBM 层次；所有 Cube TSM 操作数读取均收费。
这些读取表示 Cube 输入服务，不是额外软件寄存器副本，也没有凭空删除数据流量。
Cube 输入的物理布局与内部缓冲尚未通过 PPU 汇编验证。

## 最新结果：KV 异步分块到达与 QK 操作数流水

第四轮增加 12 个候选，共 53 个。最佳 **42.500262 μs**，Cube 平均服务忙率 **24.33%**。
比第三轮 44.433714 μs 再降低 **4.35%**；仍使用 199 KiB TSM、404 KiB 寄存器/CTA。
保持 8 query/CTA、完整 64 heads、K64、4 个 Q 槽、PV128。

- 先前已经是 global 经缓存层次直达 TSM 的异步搬运路径，不存在额外线程寄存器绕行。
- 现在 KV 也按 64 列拆分，某 K 片段到达后即可供对应 QK 使用，不再等整个 512 维 KV 到达。
- 显式记录 AIU copy command 的依赖。basic 模式不计独立命令吞吐/启动成本，仍由实际缓存、NoC、TSM 带宽与延迟约束；未另加或删除一套 AIU 带宽。
- 同一 head 组的 QK 操作数读取按 K 顺序完成，下一读依赖上一读完成；Cube 可与下一读重叠。
  这避免同时发起许多同资源读取，直到多个读取一起完成才开始 Cube。所有字节与时延都保留。

| 对照 | μs |
|---|---:|
| 第三轮最佳，KV 整块到达 | 44.434 |
| KV 分 K64 到达 | 43.399 |
| **KV 分 K64 到达＋QK 读取按序流水** | **42.500** |
| KV 分 K32 到达，8 Q 槽 | 43.107 |
| 32-head 两组同时就绪，8 Q 槽 | 53.893 |
| 32-head 错开 QK，允许前组 softmax 与后组 QK 重叠 | 52.055 |
| 同上，再将 QK 读取按序流水 | 51.091 |

最后一个方案在 CTA0/token0 中测得 head0 softmax 与 head32 QK 实际同时服务约 0.197 μs，
不是仅把依赖边删除就声称发生重叠。但分成两组使 TSM 总服务字节由 **120.21875 MiB**
增至 **184.21875 MiB**，抵消了重叠收益，因此没有采用。

最佳方案与第三轮逻辑输入/输出、计算量一致；完整复跑一致。最佳及错开 head 组方案均通过
全部 256 tokens 数值重建，最大绝对误差 6.77e-6。全网格地址、Q/P 槽保护及样本实际复用时序通过。
历史 `ROUND1/2/3.md`、配置及回执保留。位置语义：Q[t] 位于绝对序列位置127+t，
KV 窗口为行[t,t+128)，global layout 为 Q/O 的 THD 和 KV 的 LD，最后一维连续。

```powershell
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/aiu-ordered --queries 8 --live-queries 2 --columns 128 --reuse-q --prefetch --qk-k 64 --q-slots 4 --kv-strips --ordered-qk-reads
python tests/cases/microarchitecture/cv_attention/check.py build/cv-new --cases aiu-ordered --all-tokens --output build/cv-new/full-audit.json
python tests/cases/microarchitecture/cv_attention/publish.py --extra-root reuse-q --extra-root q-tiling --extra-root cv-overlap --replay verify-overlap/winner --audit numeric-audit-round4.json --full-audit overlap-full-numeric.json --round-label round4
```

## 第三轮结果：QK 分块与 Q 多槽预取（历史）

第三轮新增 11 个候选，总计 41 个。最新最佳 **44.433714 μs**，较第二轮 51.105932 μs
再降低 **13.06%**，较最初 70.486446 μs 降低 **36.96%**。平均 Cube 服务忙率 **23.27%**。

保留 8 query/CTA、64 heads/query、两个 P/寄存器状态槽和 PV128；将 QK 的 K 轴由 512
切为 8 片、每片 64。每个 Q 槽是 `[64,64] FP16 = 8 KiB`，共 4 槽、32 KiB。
135 行完整 KV 并集保留；P 共 32 KiB。总计 **199 KiB TSM、404 KiB 寄存器/CTA**。

Q 分块 i 的加载必须等 `i-4` 的 Cube 消费者完成；同一 score 的 8 次 Cube 沿 K 按序
FP32 累加。softmax 等最后一个 K 片段完成；不同 token 的 P/寄存器槽仍受旧输出 store
完成保护。每片保留实际 Q 行跨度，不能用重复/伪连续地址替代。所有 Q/KV/输出逻辑字节
与第二轮最佳相同，Cube 服务总量同为 524288 cycles；只改变请求分段与合法重叠。

| QK 的 K 分块 | Q 槽数 | Q 缓冲 KiB | 完整预测 μs |
|---:|---:|---:|---:|
| 512（第二轮） | 1 | 64 | 51.106 |
| 256 | 2 | 64 | 46.406 |
| 128 | 4 | 64 | 44.931 |
| 128 | 5 | 80 | 45.144 |
| **64** | **4** | **32** | **44.434** |
| 64 | 8 | 64 | 46.657 |
| 64 | 10 | 80 | 45.869 |

更多槽位并不保证更快；它同时改变共享 TSM/访存的请求竞争和时间顺序。本轮选择实际
完整运行的最短结果，而非按容量或预取深度推断最优。更小的 K=32/16 尚未扫描。

最佳复跑完全一致；全部 256 tokens / 8,388,608 输出数值重建通过，最大绝对误差 6.77e-6。
已验证全局地址/输出唯一覆盖、Q 槽保护、K 累加顺序、P/寄存器复用依赖和样本 trace 实际时序。
历史分别保留于 `results/ROUND1.md`、`results/ROUND2.md`；当前表及流水在 HTML 中。

```powershell
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/k64-s4 --queries 8 --live-queries 2 --columns 128 --reuse-q --prefetch --qk-k 64 --q-slots 4
python tests/cases/microarchitecture/cv_attention/check.py build/cv-new --cases k64-s4 --all-tokens --output build/cv-new/full-audit.json
python tests/cases/microarchitecture/cv_attention/publish.py --extra-root reuse-q --extra-root q-tiling --replay verify-qtiling/winner --audit numeric-audit-round3.json --full-audit qtiling-full-numeric.json --round-label round3
python tests/cases/microarchitecture/cv_attention/validate_results.py
```

## 第二轮结果：Q 复用与滚动双槽流水（历史）

最新最佳为 **51.105932 μs**，相对上一轮 65.829283 μs 降低 **22.37%**，相对最初
70.486446 μs 降低 **27.50%**。全部硬件参数不变。两轮共完成 30 个候选，历史结果保留在
`results/ROUND1.md` 和 `results/round1-summary.json`。

实现为：每 CTA 处理 8 个相邻 query，每个 query 保留完整 64 heads，PV 每次输出 128 列。
一个 Q 缓冲、两个 P/寄存器状态槽，以及 135 行 KV 并集常驻；共 **231 KiB TSM、404 KiB 寄存器/CTA**。
256 tokens 对应 32 CTA，使用 32 个 CU。虽然未用满 39 CU，但减少加载并隐藏交接等待，完整耗时仍更短。

- `Q[t]` 的所有 QK 消费者完成后才允许发起 `Q[t+1]` 加载，避免响应提前到达时需要隐藏缓冲。
- token `t>=2` 的 Q 加载还需等待 token `t-2` 的所有输出 store 完成，然后才允许复用该 P/寄存器槽。
- 所有 KV 行单独保留，无覆盖复用：首个 query 搬 128 行，后续每个只新增一行。
- 下一 token 的 Q 加载可与当前 softmax/PV 重叠；新 QK 与前一 PV 仍争用同一个 Cube。
- 操作数读取、概率转换与 TSM 写入、最终 FP32 输出以及 HBM 脏数据回写都保留。

| 每 CTA 的 query 数与方案 | μs |
|---|---:|
| 2 query，复用 Q，但串行执行，PV128 | 70.733 |
| 2 query，流水，PV256 | 58.192 |
| 4 query，双状态槽滚动流水，PV256 | 54.957 |
| 8 query，双状态槽，但串行执行，PV128 | 69.727 |
| **8 query，双状态槽滚动流水，PV128** | **51.106** |
| 16 query，双状态槽滚动流水，PV256 | 83.323 |

同为 8-query 分组，69.727→51.106 μs 是只改变合法重叠依赖的对照；并非仅通过减少字节得到。
16-query 只剩 16 CTA，并行度下降，结果变慢，因此没有采用。

最佳方案每 CU 平均服务时长 / 完整 kernel 耗时：Cube 10.341 μs / 20.23%，
VALU 4.282 μs / 8.38%，SFU 2.585 μs / 5.06%，SHFL 3.232 μs / 6.32%，TSM 19.425 μs / 38.01%。
不同资源可重叠，不把这些百分比相加当作关键路径构成。

最佳完整复跑时间与 DSL 哈希一致；新增候选均通过地址及缓冲生命周期审计。
最佳另外重建了全部 256 tokens、8,388,608 个输出，FP64 参考下最大绝对误差 6.77e-6，
通过预设 rtol=1e-3/atol=1e-4；这仍是数值重建，不是 PPU 编译执行。

```powershell
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/q8-reuse --queries 8 --live-queries 2 --columns 128 --reuse-q --prefetch
python tests/cases/microarchitecture/cv_attention/check.py build/cv-new --cases q8-reuse --all-tokens --output build/cv-new/full-audit.json
python tests/cases/microarchitecture/cv_attention/publish.py --extra-root reuse-q --replay verify-reuse/winner --audit numeric-audit-round2.json --full-audit winner-full-numeric.json
```

## 第一轮优化（历史）

基线：每 CTA 一个 token 的全部 64 heads，PV 一次计算 512 列。
最佳：仍为同样 CTA，将 PV 输出分成 4 组 128 列，前组写回与后组计算重叠。

| 方案 | 完整预测 μs | 平均 Cube 忙率 |
|---|---:|---:|
| 基线 | 70.486 | 14.67% |
| PV 128 列 | 65.829 | 15.71% |

耗时降低 **6.61%**，加速 **1.071×**。Cube 工作量保持不变，TSM 服务量从 136 MiB
增加到 148 MiB（概率矩阵被多次读取）；收益来自输出提前写回，不是减少了计算或数据量。
更细的 64/32 列、拆小 head 组均不如该方案。完整 17 个候选见 [results/RESULTS.md](results/RESULTS.md)。

## 预取对照

为避免用未计容量的“免费预取”，额外构建多 query CTA，保留独立 Q/P/寄存器槽：

- 两个 query、各 32 heads：共同保留 129 行 KV，TSM 209 KiB/CTA。
- 四个 query、各 16 heads：共同保留 131 行 KV，TSM 211 KiB/CTA。
- 第一个 query 搬完整 128 行 KV；后续每个 query 只加入一行，不重复搬入已有行。
- serial 控制：等前 query 完整输出后才加载下一 query。
- prefetch：在当前 query 计算时加载后续 Q/新增 KV 行；消费者等待自己 Q 及完整 KV 窗口到达。
- 所有槽保留到 CTA 结束，无覆盖复用；寄存器和 TSM 总量均不超过配置容量。
- 两个版本形状、算术、地址、流量、缓冲容量一致，只改变依赖允许的重叠。

| 对照 | 串行 μs | 预取/流水 μs |
|---|---:|---:|
| 2 query × 32 heads | 80.621 | 72.140 |
| 4 query × 16 heads | 110.726 | 81.757 |

预取对这些分组实现有效，但仍不如 65.829 μs 的单 query / 64 head 方案：拆分 head
重复了 Cube 从 TSM 读取 KV 的工作。不能据此断言所有其他预取实现均无收益。
这里的预取是 global→TSM 的真实输入预取，不是假定任意 Cube 操作数可直接从线程寄存器输入。

## 校验与证据

- 所有候选完整 grid 冷启动、最终脏数据 HBM 回写都计入；没有 launch 软件开销。
- 完整地址展开证明输出无遗漏/重叠，输入不越界，Cube FLOP 恒定；未触发寄存器超配裁剪。
- 数值重建根据 DSL 地址读取输入、按归约树/舍入位置计算，按实际输出跨度写回。
  检查 token 0/127/255 的全部 heads，参考使用独立 FP64 softmax 与相同 FP16 概率舍入。
  预设容差 rtol=1e-3、atol=1e-4；最大绝对误差约 5.22e-6。
- 数值校验不是全 256 token 执行，也不是硬件编译/物理 lane 布局证明；全 grid 地址与工作量另行全量核验。
- 最佳方案完整复跑周期及 DSL 哈希一致。`results/*` 保存 DSL、配置、哈希、报告、CTA 0/尾 CTA trace。
- HTML：`result/PPU15-CV-attention-optimization.html`。图中的单 CTA 服务区间与整卡耗时单独标明。
- 详细硬件 profile/源码哈希和当前 Git 提交记录在各候选 manifest；工作树补丁与生成器另行归档。

## 复现

在仓库根目录执行（使用支持 NumPy 的 Python 运行 check.py）：

```powershell
python tests/cases/microarchitecture/cv_attention/sweep.py build/cv-new/sweep
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/pv64 --columns 64
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/pv32 --columns 32
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/q2serial --heads 32 --chunk 32 --queries 2 --columns 128
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/q2prefetch --heads 32 --chunk 32 --queries 2 --columns 128 --prefetch
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/q4serial --heads 16 --chunk 16 --queries 4 --columns 128
python tests/cases/microarchitecture/cv_attention/run.py --output build/cv-new/q4prefetch --heads 16 --chunk 16 --queries 4 --columns 128 --prefetch
python tests/cases/microarchitecture/cv_attention/check.py build/cv-new/sweep build/cv-new --output build/cv-new/audit.json
```

输出目录必须全新，避免覆盖回执。`sweep.py` 仅恢复已有完整结果，未完成目录应先诊断。
`publish.py` 按本轮 `build/cv-attention/{sweep,round2,prefetch,verify}` 目录布局生成归档和 HTML。
