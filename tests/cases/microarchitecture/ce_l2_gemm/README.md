# 普通 GEMM：CE 级 L2 容量扫描

**80 CU LLC带宽诊断**：固定最优DSL、L2容量及全部其他参数，只扫描全卡LLC读写共享带宽。
原值2.6624 TB/s为359.17 us；翻倍至5.3248 TB/s降到240.08 us，Cube忙率44.91%→67.19%。
4倍和16倍为236.21/237.00 us，进入约236–240 us的平台；LLC是原配置的重要瓶颈，但不是唯一瓶颈。
见 [完整数据](results/ppu17-80cu-llc-bandwidth/RESULTS.md)、[离线图表](../../../../result/PPU17-80CU-GEMM-LLC-bandwidth.html)。
复现：`python tests/cases/microarchitecture/ce_l2_gemm/llc_bandwidth.py --output build/NEW-LLC-run --workers 3`。
默认profile没有改动，所有诊断参数和完整输入独立归档。1×完整复跑与原结果所有关键字段相等。
带宽改变也改变填充和调度顺序，故流量/命中率并非强制不变，16×略慢于4×不能解释为物理带宽越大越慢。

**2026-12-06 新增80 CU / 20 CE PPU1.7实验**：重新寻优8个候选后冻结实现，完成0–4 MiB/CE十档扫描。
默认容量359.168 us，1 MiB起平台，详见 [80 CU分析](PPU17_80CU_ANALYSIS.md)、
[寻优表](results/ppu17-80cu/TUNING.md)、[独立页面](../../../../result/PPU17-80CU-CE-L2-GEMM-capacity.html)。
下文较早的1.7数据均为旧39 CU配置，不能当作新的80 CU结果。

研究问题：固定 PPU 1.5 的计算、带宽、延迟和 CTA→CU 映射，仅改变每 CE 的 L2 容量，观察输入复用、LLC 流量和耗时。

PPU 1.7 使用独立 profile 先完成八个全尺寸候选寻优，再冻结最优实现扫描容量，见 [1.7 分析与复现](PPU17_ANALYSIS.md)、[寻优结果](results/ppu17-tuning/RESULTS.md)、[容量结果](results/ppu17-optimized-sweep/RESULTS.md)；其离线图表为 [PPU17-CE-L2-GEMM-capacity.html](../../../../result/PPU17-CE-L2-GEMM-capacity.html)，与 1.5 分开保存。

这是手写的 **tile DSL 性能实验**，不是官方 split-K 内核的测量，也不是编译器产物。没有修改既有算子的预测结果或默认硬件参数。

最新优化实现的容量扫描：[结果表](results/optimized-sweep/RESULTS.md)、[离线 HTML](../../../../result/PPU15-CE-L2-GEMM-capacity.html)。固定 256×256×16 分块，8 级 TSM / 8 级寄存器预取，256 CTA；每 CTA 使用 400 KiB 寄存器、128 KiB TSM，每 CU 驻留 1 CTA。容量点为 0、16、64、128、256、512、1024、1536、2048、4096 KiB/CE。只改变容量，不针对每个容量重新寻优；默认 1.5 MiB 结果为 402.500 µs、82.214% Cube 平均忙率。

2026-12-04 原始实现的十三档完整运行结果（0 至 4 MiB/CE）仍保留：[结果表](results/extended-sweep/RESULTS.md)、[分析](ANALYSIS.md)、[原始离线 HTML](../../../../result/history/gemm-initial/PPU15-CE-L2-GEMM-capacity-original.html)。原始报告、参数快照和生成 DSL 均在 `results/extended-sweep/`。首轮七档保留于 `results/sweep/`；新增旁路功能前后的完整基线一致性证据在 `results/engine-validation/`。原始与优化曲线不混合。

复现最新优化扫描（每次使用新的输出目录）：

```sh
python tests/cases/microarchitecture/ce_l2_gemm/sweep_optimized.py \
  --output build/ce-l2-optimized/reproduce --workers 4 \
  --cache-library build/ce-l2-gemm/gtsim_region_cache.so
```

不指定原生库可用 Python 参考缓存；WSL 下可额外传 `--source-commit <git rev-parse HEAD>`。runner 对每个容量检查实际映射、FLOP、输入/输出字节和零容量旁路，并归档独立 DSL / profile / report。

## 原始实现的固定配置

| 项目 | 数值 |
|---|---|
| M、N、K | 4096、4096、4096 |
| 数据 | A、B FP16，行主序；FP32 累加和输出 |
| CTA tile | 128×128×32；128 个 K 分块 |
| grid | 32×32×1 = 1024 CTA；没有 split-K 或 atomic |
| 计算量 | 137,438,953,472 FLOP |
| 唯一 A、B、C | 32 MiB、32 MiB、64 MiB |
| CTA 逻辑输入读取总量 | A 1 GiB + B 1 GiB，包含跨 CTA 重读 |
| 逻辑输出写入总量 | 64 MiB，只写最终 C |
| CTA 资源 | 4 warp，80 KiB 寄存器预算，32 KiB 双缓冲 TSM |
| CU / CE | 当前 profile 的 39 CU、每 CE 最多 4 CU，共 10 CE |
| CTA 映射 | CTA ID % 39；每 CU 独立 FIFO，不随容量变化 |
| 缓存初态 | 每组重新创建模拟器，全部冷启动 |

`run.py` 生成 `gtsim.region.v2`，保留真实矩阵的行跨度和 CTA/K 偏移。A 沿 N 方向被复用，B 沿 M 方向被复用，C 输出区间互不重叠。
CTA ID 的 x/N 方向先递增，因此相邻 CU 的初始 CTA 共享 A；没有针对某个容量重新排序。

两个 K 分块构成一个参数化 period，以两个不同的 TSM view 明确表达双缓冲。下次覆盖同一槽前等待前一次 Cube 消费完成，累加器沿 K 有反馈依赖。不同槽的 load 可以与 Cube 重叠。

## 通路与近似

- 输入使用统一的 AIU 类路径：从 CE L2 查询，miss 再访问 LLC/HBM，然后写 TSM。输入绕过 KVD；不是绕过缓存。
- 同一个 K tile 内显式建模 TSM 读服务后再进行 Cube 服务；这是所有扫描组一致的保守边界，未宣称编译器采用此调度。它可能降低容量收益的可见程度。
- 输出从寄存器经 KVD/L2/LLC 写出；最终耗时包含 LLC 脏数据排空到 HBM。
- 基础模型保留有效字节 LRU、容量、带宽、存储增量 latency、计算峰值与物理容量驻留约束。没有 cache-line 取整、请求队列/在途上限、量化、scale 或输出转换。
- 相同地址的并发 miss 不合并；尚未完成的填充不能提前命中。因此不能把“多 CU 同时请求同一数据”直接算作一次下游读取。
- 容量扫描不同时改变 L2 带宽/延迟；它不是物理 SRAM 面积、功耗或真实容量—时延曲线研究。
- 当前 32 MiB LLC 等 profile 数值保持不变。正容量扫描只改容量；新增的 0 容量点是删除 CE L2 阶段的对照。
- `local_cache_bytes=0` 时不查询/填充 L2，也不收取其 SRAM 服务和增量 latency；KVD/LLC/HBM、CE 拓扑、256 B/cycle/CE 返回链路与全片 NoC/LLC 带宽均保留。命中率为“不适用”。

**2026-12-04 补充核查：TSM 假设限制了本例的 Cube 忙率。** `shared_bytes_per_cycle=128` 来自 [ISSUE 7 §1.5](../../../../docs/issue/007-ppu15-compute-roofline-model.md#15-本轮-tsm-参考假设) 的普通 TSM 读写 GPU 参考方案，不是已经校准的 PPU Cube 取数带宽。用户后续 `tsm-mix` 摘要中的约 101 B/cycle 是该普通读写测试的有效吞吐，不能证明 AIU 写入与 Cube 读取也共享这一个预算。本 DSL 对这一共享关系的扩展尚缺证据。

当前 128×128×32 分块每轮向 TSM 写入 16 KiB、读取 16 KiB，按同一 128 B/cycle 端口共需 256 cycle；1.5 Cube 计算只需 128 cycle。即使双缓冲完全重叠，该预算也把平均 Cube 忙率上限限制在约 50%，还未计 LLC/NoC 与首尾成本。因此本实验尚不是已校准的高忙率 GEMM 基线，不能据此断言真机只能达到约 45%。需先核对 AIU 写入、LSU 普通访问和 Cube 取数的端口范围及混合争用；不直接为达到 90% 而调整参数。

## 运行

从仓库根目录执行，无需 PPU SDK 或实卡：

```sh
python tests/cases/microarchitecture/ce_l2_gemm/check.py
python tests/region_fixed_placement.py

# 仅构建并验证完整 DSL
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --output build/ce-l2-gemm/validate --validate-only

# 单个容量，单位是每 CE 的 KiB
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --output build/ce-l2-gemm/one --capacities-kib 1536

# 7 档完整扫描；原生区间缓存仅加速宿主执行，不改变模型
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --output build/ce-l2-gemm/sweep \
  --capacities-kib 128 256 512 1024 1536 2048 4096 \
  --cache-library build/gtsim_region_cache.so

# 小容量及无 L2 对照
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --output build/ce-l2-gemm/small \
  --capacities-kib 64 32 16 8 4 0 \
  --cache-library build/gtsim_region_cache.so
```

Windows 可使用同 ABI 的 `.dll`，或者不传 `--cache-library` 使用 Python 参考缓存。
WSL 读取 Windows Git worktree 时可用 `--source-commit <git rev-parse HEAD>` 明确提供版本。实际脚本和模型文件的 SHA-256 另行记录，不能只靠 Git HEAD 描述未提交源码。

`--shape M N K` 可以修改矩阵形状；`--tile BM BN BK` 指定分块（默认 128×128×32）。要求 M/N 分别整除 BM/BN，K 整除 `BK × stages`，不通过偷偷 padding 或遗漏尾块改变工作量。
小规模验证示例：`--shape 256 256 128`。它只用于检查，不能替代 4096³ 的容量实验。

## 固定硬件下的 Cube 忙率优化

`--operand-pipeline` 将 TSM 读取与 Cube 拆为不同区域，显式保留寄存器操作数缓冲；`--stages` 指定 TSM 槽数，`--register-stages` 指定寄存器槽数（必须整除前者，默认与前者相同）。未指定该开关时仍使用原始串行边界，旧容量扫描不被覆盖。

- `load(k)` 写 TSM，等待同一 TSM 槽前一次 `read(k-stages)` 完成。
- `read(k)` 等待 `load(k)` 以及同一寄存器槽前一次 `Cube(k-register_stages)` 完成。
- `Cube(k)` 等待 `read(k)` 与 `Cube(k-1)` 的累加器反馈。
- 因而下一轮取数与当前计算可以重叠，但不会覆盖仍在使用的 TSM、寄存器或累加器。
- 寄存器预算 = FP32 累加器 + 全部 FP16 操作数缓冲 + 固定 16 KiB 余量；TSM 预算 = 全部输入缓冲。runner 拒绝寄存器超容量候选，不使用 basic 模型的超额截断近似。
- 全部 TSM 读写仍共享配置中的 128 B/cycle/CU，且保留各级容量、延迟、峰值、冷缓存和最终 HBM 写回。

2026-12-04 首轮完整 4096³ 已测 8 个优化候选，首轮最优为四级方案：**404.533 µs，Cube 平均忙率 81.8008%**；原始方案为 736.079 µs、44.9560%，加速约 1.82 倍。BK=32 的八级 TSM 预取为 411.241 µs，并非缓冲越多越好。见 [首轮对照与输入](results/cube-utilization/RESULTS.md)、[首轮离线页面](../../../../result/history/gemm-initial/PPU15-GEMM-cube-utilization.html)。后续 BK=16、8 级预取的已完成结果为 402.500 µs、82.214%，最新容量扫描采用此实现。

复现首轮最优完整 4096³ 候选（当前 PPU 1.5 profile、1.5 MiB L2/CE）：

```sh
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --output build/cube-util/reproduce \
  --tile 256 256 32 --operand-pipeline --stages 4 --register-stages 4 \
  --capacities-kib 1536 --cache-library build/ce-l2-gemm/gtsim_region_cache.so
```

该最优候选占 128 KiB TSM、400 KiB 寄存器/CTA，一个 CU 驻留一个 CTA。全矩阵 256 CTA；只是修改分块与调度，不删除输入/输出或计算工作。它是可执行的性能 DSL，不是已由 SDK 编译验证的内核，寄存器预算按 FP16 字节存储估算。

每个 256×256×32 tile 有 512 周期 Cube 服务，32 KiB TSM 写入加 32 KiB 读取也为 512 周期。相对于原始 128×128×32，计算量增加四倍、每 tile 输入增加两倍，跨 CTA 逻辑输入总量从 2 GiB 降为 1 GiB，TSM 总服务量从 4 GiB 降为 2 GiB。忙率增加来自复用与合法重叠，未改变峰值分母。

256 个 CTA 固定映射到 39 CU，每 CU 6 或 7 个 CTA。在这个划分下，仅尾波不均衡就将全卡平均忙率上限限制为 `256/(39×7)=93.77%`，首尾搬运、初始化/输出、各级存储等待和共享资源争用会进一步降低忙率。81.80% 是本轮最优已测结果，不是所有合法 DSL 的全局最优证明。

`--cta-order column-major` 或 `--cta-order grouped-2x2` 可比较 CTA→CU 映射；默认 row-major 保留原始映射。排序决定映射的 rank，每个 CU 内仍按 CTA ID FIFO，不宣称实现了跨 CU barrier 或 cache broadcast。

`--layout tile-major` 是单独的地址表示/布局诊断：全局矩阵预先按 tile 连续存放，仍然没有按 CTA 复制输入，布局转换成本不计。正式容量扫描使用默认 `row-major`，不同布局结果不能混入同一张容量曲线。

每组生成独立 cfg，程序断言它与基础 cfg 的唯一有效差异是 `local_cache_bytes`。运行结束校验所有 CTA 的实际 CU 映射、逻辑搬运量和完成量。

0 容量另外断言没有 L2 缓存实例、L2 命中/缺失统计和 L2 物理服务量。它移除了整级缓存，可能比低命中率的小正容量更快；这不是错误地把缓存容量变为无限。

最小正容量点 4 KiB 小于单个 8 KiB 的 A/B 输入 tile。模型按有效字节 LRU 保留能容纳的部分，后续重叠请求仍可能部分命中，不会把“装不下整个 tile”直接当作禁用缓存。

只重新生成已有结果的页面，无需重跑仿真：

```sh
# 绘图需要 matplotlib 和中文字体，生成 PNG/SVG；主图 0–4 MiB，附 0–64 KiB 放大图
python tests/cases/microarchitecture/ce_l2_gemm/plot.py \
  --summary tests/cases/microarchitecture/ce_l2_gemm/results/extended-sweep/summary.json \
  --output result/PPU15-CE-L2-GEMM-capacity

python tests/cases/microarchitecture/ce_l2_gemm/report.py \
  tests/cases/microarchitecture/ce_l2_gemm/results/extended-sweep \
  --engine-control tests/cases/microarchitecture/ce_l2_gemm/results/engine-validation/control.json \
  --output build/ce-l2-gemm/rerender \
  --html result/PPU15-CE-L2-GEMM-capacity.html \
  --chart-svg result/PPU15-CE-L2-GEMM-capacity.svg
```

SVG 被内嵌进 HTML，复制 HTML 到其他设备即可离线看图。单独的 PNG/SVG 位于同一个 `result/` 目录，便于放入文档。

## PPU 1.7 同条件扫描

同一个 builder 显式传入 `configs/ppu17/device.cfg`，保持完整 4096³ GEMM、128×128×32 分块和固定 CTA 映射。当前 1.7 参数为 FP16 Cube 850 TFLOPS、HBM 6 TB/s、216 GiB；未提供的 CE/CU 拓扑及 LLC/L2/KVD/TSM 参数沿用 1.5，不随 Cube 算力同比放大。

```sh
python tests/cases/microarchitecture/ce_l2_gemm/run.py \
  --profile configs/ppu17/device.cfg \
  --output build/ce-l2-ppu17/sweep \
  --capacities-kib 0 4 8 16 32 64 128 256 512 1024 1536 2048 4096 \
  --cache-library build/gtsim_region_cache.so
```

绘图与 HTML 的设备名称从参数快照读取；纵轴根据实际结果确定。原有 1.5 结果保持独立，1.7 使用 `PPU17-CE-L2-GEMM-capacity` 文件名。

## 阅读结果

- `gemm.region.json`：手写 builder 生成的可审计输入。
- `placement.json`：完整 CTA→CU 映射；通过运行器的固定映射入口执行。
- `base.cfg`、`l2_*KiB.cfg`：硬件参数快照。
- `l2_*KiB.report.json`：仿真原始工作量、服务量、缓存统计、最终 drain、宿主用时。
- `summary.json`：输入/源码 hash、版本和汇总。
- `../engine-validation/control.json`：合并引擎版本时的显式验证证据；对应完整 1.5 MiB 重跑的周期、缓存、资源服务、工作量和事件数必须全部相等。七个正容量的小规模对照输入及结果也随附归档。

Cube 平均忙率为 `各 CU 的 Cube 忙碌时长之和 / CU 数 / kernel 总时长`。本例 Cube 作业执行时按峰值提供服务，因此等价于 `Cube 累计纯服务周期 / (39 × 整体周期)`，也等价于全卡平均算力占峰值的比例；不是实卡 ACU active 指标。
L2 命中率按有效读字节计算；LLC 读流量包含多 CU 重复请求，不能拿它直接当唯一输入大小。
宿主运行秒数与预测 kernel 微秒数分开记录。

当前 profile 下，完整矩阵的全卡 Cube 理想服务下限约 330.91 µs，TSM 总服务量为 4 GiB。按固定映射，最繁忙 CU 有 27 个 CTA，其 TSM 服务下限约 680.57 µs（尚未加存储到达延迟和收尾）。因此即使提高 L2 命中率，也不能消除这项固定服务成本。

先看 L2 命中和 LLC 流量是否变化，再看耗时。流量减少但耗时不变，说明容量收益被其他固定瓶颈限制；不能据此判断共享缓存没有作用。

发布后执行 `python scripts/organize_results.py`：完整版 HTML 留在 result 根目录，单张 PNG/SVG 移入 figures/，旧结果移入 history/。详见 [结果导航](../../../../result/README.md)。
