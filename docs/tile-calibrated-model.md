# Tile 模型的依赖延迟、缓存填充与 TSM 竞争

[SDK, BM & DeepSeek](tile-calibration-evidence.md)

在仓库根目录运行以下命令。原有命令仍默认使用 `basic`。为了逐项对照，新增的三项建模由 `--model calibrated` 启用。可以省略 `--calibration` 使用示例文件中的默认值，也可以只覆盖其中几个字段。

```sh
python scripts/gtsim_region.py workloads/regions/elementwise.json --model calibrated --calibration docs/benchmarks/tile-calibrated-example.json --report build/elementwise.json
python tests/region_calibrated.py
```

检查报告的 `effective_parameters.calibration`、`accounting.cost_sources` 和 `memory_stats`。硬件容量、吞吐、存储路径时延仍从所选 device.cfg 读取。此次保留原有 CTA 容量准入，不增加 warp 槽、寄存器溢出、队列深度或启动时间限制。

## 计算依赖

每个 FU 的服务时间仍由按执行粒度取整后的工作量除以吞吐得到。结果可用时刻还受真实数据依赖限制。在一个 FU 执行完当前任务后，其他已就绪的任务可用这个 FU，不必等待前者的依赖延迟结束。

同一向量单元、相同宽度且逐元素依赖可证时，在两次计算之间取吞吐时间和首组结果延迟的较大值。最后一组还有收尾延迟。归约、跨索引、不同 FU 或未经证明的操作保留完成依赖。手写模板只有明确满足逐元素条件时才可标注 `"dependency_scope":"elementwise"`，缺省为 `complete`。硬件表中的吞吐不等于一条物理指令的最小规模。

例子采用 128 元素/周期和 4 周期 FP32 FMA 链间隔。10 次依赖的 128 元素 FMA 需要 40 周期，独立任务能利用中间的空闲时间。换成 1024 元素，10 次 FMA 的吞吐需求为 80 周期，最终结果在第 83 周期就绪。BF16 Cube 按独立累加器个数及 K 方向深度估算递归间隔。只有配置中具备 `dependency.cube.*` 的精度会增加该约束。

`dependency_latency=false` 可关闭本项。配置文件中的 `dependency.cost.*` 优先于 FU 级的延迟假设。FP32 FMA、FP32 shuffle_xor 和 BF16 MMA 分别采用配置中的 4、6、10 周期，其余向量操作的代理值可在 JSON 中调节。RCP 缺少独立吞吐参数时借用 FP32 exp2 的吞吐。

## 分级读填充

每级只对未命中的区间向外对齐、合并，再扣除已驻留的字节。下一级接收实际需要填充的区间。消费者仍只收到请求的数据。开启 `merge_misses` 后，同一缓存实例、同一分配中相交的在途填充只从下层读取一次，等待者在相应区间全部返回后继续。旁路 L2 时不生成 L2 填充。

- `kvd_fill_bytes`、`l2_fill_bytes`、`llc_fill_bytes` 各自取正的 2 的幂。设为 1 可恢复按有效字节读填充，另设 `merge_misses=false` 关闭在途合并。
- 各级默认的 64 B 用于敏感性实验。假设每个分配起始对齐，尾部按填充粒度补齐。替换仍按字节 LRU，写入和脏字节回写仍按有效字节计费。未引入固定包头、每事务发射费用或物理 MSHR 数量。
- `KVD:miss_bytes` 统计到达 KVD 时没有命中的请求字节，`KVD:fill_bytes` 统计实际向下发起的填充，`KVD:merged_fill_bytes` 包括合并掉的重叠填充。`bytes:HBM:read` 统计最终抵达 HBM 的读量。这几项含义不同，不能相加。

## TSM 竞争

按 CU 分别约束矩阵读和普通 TSM 服务。当前 PPU 1.5 配置为 512 和 256 B/cycle。普通服务也包含 AIU 写 TSM。设两类工作各自单独的服务时间为 R、W，令 f 为 `tsm_shared_fraction`。同时连续就绪、无其他依赖时，总服务时间为

```text
max(R, W, f × (R + W))
```

f=0 时独立，f=1 时完全共享。默认 0.775 用于近似 v3 平衡读写实验中混合时间约为单向较慢一侧的 1.51～1.60 倍。R=W=100 周期时对应 155 周期。该系数只约束同时竞争的工作，无法据此推断物理端口数量。读写方向尚未细分到所有普通 TSM 指令。

## SDK 汇编校验

双层 IR 的 PASM 校验与模型模式可分别选择。先校验，再使用同一组参数去掉 `--validate-only` 并换一个报告路径运行。以下文件名需替换为实际输入。

```sh
python scripts/gtsim_region.py bundle.json.gz --kernel SYMBOL --inputs inputs.json --model calibrated --dsl-precision pasm --pasm-file kernel.s --pasm-receipt receipt.json --require-pasm-coverage --validate-only --emit-region build/checked.json --report build/check.json
```

沿用 `gtsim.copy-receipt.v1`。在 `kernels[SYMBOL]` 下，`copies` 记录直接搬运，可选的 `refinements` 以编译器 origin 为键，每项须有 `device_nodes` 和从 1 起算的闭区间 `lines`，且区间互不重叠。只有经过审核的映射可用于修正。可运行的最小验证样例见 [回归测试](../tests/region_calibrated.py)，校验逻辑见 [解析器](../scripts/gtsim_sdk_refine.py)。

| kind | 额外证据 | 修正范围 |
| --- | --- | --- |
| indexed | allocation、indices、index_strides、source_strides、row_count、row_bytes、lane_bytes、warp_slots、loop_repeats，非零等待另需 counter | 专门化 CTA 的索引、等待、读宽度、TSM 写量及地址多重集合。保留无效索引对应的填零。 |
| vector | op、dtype、path=normal_serial、opcodes | 已审核的 FP32 直线正常路径，按指令序列展开。不会自行推测分支概率。 |
| fence | after | 有块同步证据的同阶段前后依赖。 |

`--require-pasm-coverage` 会拦截识别到但未校验的全局读到 TSM 的搬运。它不负责证明所有向量指令、控制流和动态 spill 已经对齐。请同时查看 `analysis.copy_calibration`、`analysis.sdk_uncovered_transfers` 和 `analysis.sdk_refinements`。寄存器及栈信息只用作静态审计。一次汇编的映射不能复用于其他编译产物。

## 快速阅读 DSL

可在原有命令中加上 `--overview` 输出 Markdown。支持 `basic`、`calibrated` 和 `legacy`，不影响模拟。只想看图的结构时可与 `--validate-only` 一起使用。

```sh
python scripts/gtsim_region.py tests/data/tile_bundles/softmax8x1024.json.gz --model calibrated --validate-only --report build/check.json --emit-region build/softmax.json --overview build/softmax.md
```

优先看每个阶段的迭代次数、窗口和前驱。以 `r6…r69` 为例，它表示连续的 64 个区域，操作列给出每个区域的模板，前驱列列出所有成员的前驱并集。只有直接依赖的短链才用箭头，其他操作列出数量。前驱标记 `[i−1]` 表示上一轮的依赖，`all` 表示等待所有 lane。GM、TSM 和 Reg 后面的名字可直接在原始 JSON 的 allocations 中查到。特化程序只展示 CTA 0 所属版本。

摘要不参与仿真。需要检查依赖距离、单个地址、等待证据或首尾分块时，使用同一次导出的 JSON。修改 IR、PASM 校验证据、整数输入和编译选项后应重新生成 DSL。

## 回归与速度对照

固定同一份 DSL、模型模式和缓存后端，对照调度优化前后的完整结果。调度器预存模板入度及后继，只在事件完成时唤醒对应节点，同时就绪的任务按 DSL 原始顺序处理。用 `host.load_validate_seconds` 查看载入和校验，用 `host.simulate_output_seconds` 查看模拟和输出。纯仿真计时需在 Program 构造完成后单独测量 Simulator.run()，避免把编译和文件输出计入调度收益。

### Optional KVD read latency sensitivity

`--model calibrated --calibration <json>` accepts `{"kvd_read_tail_cycles":90}`.
This replaces the incremental KVD read leg only. An omitted or null value
keeps the profile. It does not charge a second full hit time on top of
the original KVD latency. It leaves KVD writes, L2 bypass of KVD, lower
cache increments, transfer service and CTA admission alone.

The independent hot single-warp pointer chain gave about 91 cycles per
dependent step at 1300 MHz across unroll factors. A 90-cycle tail reserves
roughly one cycle for transfer and instruction bookkeeping. This is a
sensitivity setting, not a measurement of an isolated SRAM. The chain
also includes address dependencies. Check serial and parallel paths
separately before promoting such a setting.

### Execution-mask dependency path

Only explicitly reviewed DSL can add a `mask_chain` in calibrated mode.
An example is `{"id":"p","kind":"mask_chain","compare_steps":2,"mask_steps":8,"source":"reviewed E8M0"}`.
This models the interval after a load until the warp can issue the next
dependent instruction. In parallel, account for SIMD throughput once,
and make the next load depend on both. The timer has no FU service or
useful operations. It expires after `compare_steps * simd_cycles +
mask_steps * mask_issue_cycles` cycles, or zero with dependency latency
disabled. Generic `delay` keeps its existing basic-mode semantics.

These are assumptions for sensitivity analysis. The defaults reuse the
four-cycle SIMD latency proxy for each dependent compare, and assume one
cycle per serial mask/control instruction. A flush is counted as an
instruction only. No stall duration has been measured. Do not apply a
timer to ordinary independent operations or statements on unverified
branch paths. Counters or a controlled masked-conversion chain are needed
before using this approximation as a default in the TIR adaptor.
