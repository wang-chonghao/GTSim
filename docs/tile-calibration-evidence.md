# PPU 1.5 Tile 模型校准和复测

当前采用独立开关。保持 `basic`、设备峰值表、occupancy 策略和已有结果页不变。只在 `--model calibrated` 下支持读请求和时间窗口参数。SDK 证据随具体 kernel 输入，不能从一个算子推广到整个家族。未通过全部检查的数字仅作敏感性分析。

## 一、先把工作量和时间拆开

|问题|实现|尚待确认|
|---|---|---|
|稀疏访问|按 allocation 和缓存层分别统计 requested_lines、issued_lines、merged_fill_bytes。HBM 再统计 requested_bytes、estimated_sectors、read_batches|各层真实填充粒度、合并范围、地址对齐|
|普通搬运|经审核的 vldcnt 滚动窗口按 warp 保留已经退休的 load 依赖|多 origin 混排、无法证明顺序的计数器、分支和 spill|
|向量解包|检查转换链前后 TSM 宽度、类型链、汇编直方图。另计额外 SIMD 发射工作|掩码、每种指令的服务率、真实动态频次|
|计时|同时报告 drain 前时间、排空时间、含排空时间和可选的事件窗口估算|相同设备、二进制和输入下的纯设备时长及窗口固定开销|
|小并发|每 CTA 共享读注入预算，同时保留全卡读上限和原有 HBM 读写共享上限|连续读结果是否适用于短包、AIU、写入和不规则访问|

### 公开数据能说明什么

取 [BM 原始 ACU 表](https://gitcode.com/xxy20183691/BM/blob/9221f6624d7c3525bb8cd31fd1c7f50967accf01/BW/test_dram_climb/results/ai_bench_cache_card7_20260930/profile_summary.csv) 的 10 个点，dram_read_bytes / dram_read_sectors 都等于 16 B。这是该计数器的换算单位。默认仅统计，先按同批次地址区间求并集。开启 `round_dram_reads` 后才向上取整计读服务量，且不会把额外字节写回缓存。假设各 allocation 基址按所选粒度对齐，各批次之间不再次合并。不要据此设置 KVD、L2 或 LLC 的行大小。

[BM 并发扫描](https://gitcode.com/xxy20183691/BM/blob/9221f6624d7c3525bb8cd31fd1c7f50967accf01/BW/test_dram_climb/results/card4_optimized_20260930/README.md) 使用 ZW-M890P、39 CU、8 GiB 连续读、512 线程/CTA。输入是用户请求 GB/s，横轴为启动 block 数。用 4、16、32、48、64 个 block 的每 block 带宽中位数 18.52652 GB/s，取 156 个 block 的 2190.536 GB/s 作本负载上限。对其余 8 个点，min(blocks × 18.52652, 2190.536) 的中位绝对百分比误差为 3.54%，最大 12.56%。该验证仅针对这条静态扫描曲线，不能代表 GTSim 的耗时精度。

```sh
python scripts/gtsim_calibration_evidence.py bm /path/to/BM/BW/test_dram_climb/results
```

模型对每个正在从 HBM 读取的 CTA 施加共享约束，多个请求不能各自占一份配额。随请求完成重新分配。仅在相似负载上试用 `--calibration docs/benchmarks/bm-read-envelope.json`。两个 GB/s 字段默认均为 0，表示不额外限制。不要再乘一个只与 grid 大小有关的折扣。不要将这条曲线套给 LLC 命中、TSM 读写、NoC 或 store。该上限涵盖测试程序的发射与延迟影响，和显式等待存在重复计费风险。

## 二、SDK 校验和可复现回放

按 [模型说明](tile-calibrated-model.md) 先检查 bundle、目标架构、源码和编译选项。用同一组参数先加 `--validate-only --emit-region build/checked.json --report build/check.json`，通过后去掉这两个验证选项，以原始 bundle 重跑并另存报告。要求可信对照时保留 `--dsl-precision pasm --pasm-file kernel.s --pasm-receipt receipt.json --require-pasm-coverage`。此门槛检查搬运覆盖，不能证明向量指令耗时或设备端语义完全一致。未覆盖项单列，不能把诊断结果放回精度主页。

- 普通搬运示例。先发 A、B，出现 `s.wait vldcnt(1)` 并立即消费 A，再发 C。若凭据已证明 `counter=ordered_vector_loads`，则 C 等 A，不等 B。与此同时，B 的 TSM 写仍必须等待 B 完成。未确认的计数器、含无关读取的滚动窗口、缺失或乱序的消费保留拒绝。保持原 warp 地址、总字节、TSM 目的和对外完成边界。AIU 和直接异步搬运不应用这条同步路径规则。
- `kernels[SYMBOL].refinements[origin]` 新增 `kind=conversion_issue`。需有 `device_nodes`、`lines`（从 1 开始的闭区间，包含前后两条 TSM 指令）、`path=reviewed_issue_proxy`、`dtypes`（按顺序的输入、中间和输出 dtype）、`elements_per_lane` 和审核过的 `histogram`（每个支持的向量 opcode 及数量）。同一 origin 的重复实例采用该模板，需人工核对展开和边界。只接受单一 TSM 读、连续 cast、单一 TSM 写。未知操作、分支、夹杂全局读或位宽不符时拒绝。
- 每个 chunk 的额外 lane 操作为 向量条数 × chunk 元素数 / 每 lane 元素数 − 已计 cast 元素数。按现有 bitwise uint32 速率折算，无额外依赖尾延迟。只增加 `pasm_extra_lane_ops`，不虚增有用 FLOP、源数据量或目标存储。该路径显式标记 `diagnostic_issue_proxy`。一个窗口不是全程序动态指令数证明。

## 三、DeepSeek V4.1 Flash 对照

PPU 1.5，配置 SHA-256 前缀 `71dde37eb8f7`，同一用例各列沿用同一 bundle、输入和 PASM。使用本地存档的 hgcc 2.2.0-663c22 汇编，未在实卡重新编译运行。下表单位为 µs。实卡是此前提供的 hot_median_us，未证明与本地编译产物逐字节相同。两列仿真都未加入固定启动时间。右列专门检查极端迁移假设，不推荐作默认配置。

|用例|实卡热态|校准模式及已审核片段|额外套用 BM 读约束|搬运门槛|
|---|---:|---:|---:|---|
|expert_up_t32|422.2|136.017|162.582|未覆盖 6 个普通搬运 origin，含转换估计|
|attn_decode_b1_s1_l8192_r0|189.6|103.483|111.247|通过，包含索引回放|
|quant_hidden_t32|5.2|2.269|2.317|通过|
|sinkhorn_t32|7.8|2.987|3.003|仅检查了部分向量和同步，普通搬运未覆盖|

FP4 对照不加转换估计为 84.391 µs。在该归档的 op11、op23、op31 分别抽取 458–1375、3273–4126、5685–6538 行，每 16 个权重有 241 条向量指令，扣除 32 个已建模 cast。每 128 元素 chunk 新增 1672 个 lane 操作，18 CTA 共增加 154091520。工作量对账中其他字段完全一致，HBM 读均为 6435840 B。其余混排窗口未作为独立校准凭据。转换估计只解释初始差额约 15.3%。

Decode 固定同一个已通过搬运门槛的 DSL，只改读填充粒度。每次的 HBM 读量均为 197376 B，模型的 HBM 批次来自递归缺失请求，不能当成 ACU 物理事务数。

|KVD / L2 / LLC，B|HBM 读批次|预测 µs|
|---|---:|---:|
|1 / 1 / 1 或 16 / 16 / 16|2059|357.704|
|32 / 32 / 32|1035|188.156|
|32 / 64 / 64|523|109.391|
|64 / 32 / 64 或 64 / 64 / 32|523|103.483|
|64 / 64 / 64|523|103.483|
|128 / 128 / 128|267|61.152|

仅将 1 B 模式的 HBM 计费取整到 16 B 不改变结果。该例主要对分层缺失次数和等待敏感。禁止根据单点接近实测反推各级粒度均为 32 B。

## 四、内网最小补测

在原有 SDK 容器中、固定时钟和空闲单卡，先跑 Sinkhorn 和量化。以下命令以 GTSim 根目录为起点，每次换一个全新的输出目录。同一组 repeat 只编译一次，复用同一个 launch 和输入。启动前确保该卡已分配给当前任务。

```sh
D=tests/cases/deepseek_v41/batch_20261202
python "$D/deepseek_v41.py" case build/sink-graph --suite important --cases sinkhorn_t32 --timing graph --repeat-scan 1 4 16 50 128 --samples 11 --clock-note 1300MHz
python scripts/gtsim_calibration_evidence.py timing build/sink-graph
```

1. 使用 `--timing event` 换输出目录重复，不能混用两种时间。再用 quant_hidden_t32 作留出检查。核对实测频率、无并发干扰、每个子目录验证通过、二进制和输入哈希一致。若导出失败或哈希不一致，停止定参。
2. 按原 runner 的 `run --acu` 或 `case --profile-one` 采集同实现、同样热状态的设备时间，核对二进制和 kernel 次数。多段串行取总时长，重叠时取实际并集。不要用带 profiler replay 的墙钟时间。检查 ACU 和 graph 的差别。
3. 用每次热态样本乘回 repeat，按各档窗口总时间中位数拟合 T(N) = 固定开销 + N × 单次耗时。只有同口径的 ACU 内核时间确定后，才给 timing 命令追加 `--kernel-us 数值`。单次耗时减 ACU 时长是待验证的每次间隙。负数或最大相对残差超过 5% 时不输出候选。5% 只是筛选阈值。禁止直接用冷、热差值补启动开销。
4. 验证通过后将候选 `event_gap_us`、`event_window_us` 和目标 `event_launches`（原窗口如 50）放入单独校准 JSON。`timing_comparison.event_us_per_launch_if_serial` 只表示每次完整排空、串行执行时的事件时间估计。原始 `microseconds` 不变。若跨 kernel 复用或排空重叠，单独分析。
5. 缓存补测先固定一个 CTA、一个 warp，两个相依 4 B 读取，基址 256 B 对齐，第二次偏移 4/8/16/32/64/128/256 B。每组换新基址，保留冷对和热对，核对 PASM 实际两次 load。比较增量 KVD、L2、LLC 请求及命中、DRAM sector、延迟拐点。再改成独立同址读取对照在途合并。逐层隔离上层命中，不能仅凭 DRAM 事务确定 L1。
6. FP4 优先核查混排读取、动态 vldcnt、掩码活跃 lane、转换 opcode 和等待占比。读并发先对同一读 kernel 改 threads 和 grid，再分别测 AIU 和普通读取。保留未参与拟合的 block 数和 shape 检验跨负载迁移。

## 审计边界

L0 核对归档双层 IR 和 PASM 绑定，尚未取得实机同一二进制。L1/L2 沿用原分块、CTA 分工和输入，未新增分块或重新证明全部输出写者。L3 核对每组带宽对照的工作量一致，FP4 向量补量单列。L4/L5 覆盖已审核的搬运及等待，未重新验证所有资源生命周期。FP4 缺 op2、4、6、8、12、18，Sinkhorn 缺 op0 到 op3。L6 仅作模型敏感性回放，实卡计时仍需验证。

四组基线和读带宽实验各自的 receipt SHA-256 一致。按上表顺序，PASM SHA-256 前 12 位依次为 `71a35fd3ba9b`、`8e9bd3b961a6`、`d045d35cb11a`、`2e144c9ed756`。
