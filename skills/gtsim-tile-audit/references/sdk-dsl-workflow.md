# 用 SDK 汇编生成第二份可复核的 DSL

同实现、同分块时，先让 Adaptor 翻译区域与依赖，再手写描述编译差异的 JSON 回执。经检查的回执在构图期间生效，得到一份可独立运行的 Region DSL。这样能保存每一项变化的来源，避免手工重抄无变化的区域。若需要改变分块、融合、输出或算法，重新生成源码和 bundle，并把它当作新实现独立审计。

## 1. 快速版和指令清单

以下在仓库根目录执行。目录须是本轮独有。示例固定 calibrated 模型以便对照。standard / pasm 控制 DSL 来源，basic / calibrated 控制仿真策略，别同时修改两项。可用 `--cache-library` 指定同一版加速库。直接设备 TIR 适合初筛，高精度入口需要双层 bundle。多 kernel 分别选择实际 launch 的符号和输入。

```sh
mkdir -p "$OUT"
python scripts/gtsim_region.py "$BUNDLE" --inputs "$INPUTS" --kernel "$SYM" --model calibrated --profile "$PROFILE" --validate-only --emit-region "$OUT/fast.json" --overview "$OUT/fast.md" --report "$OUT/fast.check.json"
python scripts/gtsim_sdk_review.py "$OUT/fast.json" "$ASM" --bundle "$BUNDLE" --out "$OUT/inventory.json"
```

只有快速预测需求时可跳过第二行，直接回放 fast.json。对照模式先不看实测耗时。核对源码、设备源码、编译命令、架构、SDK 版本、宏、优化等级和产物。inventory 的 static_opcodes 只统计所选函数内的静态指令。pairs 给出一轮普通搬运的候选，other_loads 包含非搬运读取和无法证明的配对。它们都不是审核结论。

## 2. 手写差异

提取 inventory 的 receipt_draft 作为 JSON 根对象。SDK 字段故意留空。从真实记录填写 sdk 和 options.sdk，保留其余签名。逐项查 device_operations、origins、设备源码、PASM 的 .loc、循环和地址增量。不要用列表下标自动把 origin 和候选 zip 起来。核对循环次数、序言与尾声的动态实例。所有 lines 都是原 PASM 全文件 1 起算闭区间。

|场景|回执写法|需要单独证明的事项|
|---|---|---|
|连续普通搬运、AIU、直接异步搬运|见 [PASM 搬运审计](pasm-copy-audit.md)|源和目的地址、槽位、完成条件、异步组|
|单轮普通读取和其他来源交错|copies[origin] 写入 kind=sync、device_nodes、allocation、warps、rounds=1、lane_bytes、lines=[load,store]、load_addresses=[load_address] 和核对后的完整 pair 对象。非零门槛仅在有依据时填写 counter=ordered_vector_loads|只允许区间穿插，不能重复认领同一 load/store。寄存器区间、等待、地址操作数由解析器复核。跨 origin 的等待和依赖不会自动提前|
|仅前 N 个线程执行标量复制|上一项追加 active_threads、guard_line、thread_register。guard_line 指向 cmp.lt。核对 TIR threadIdx.x < N、PASM 掩码、线程号来源和 TSM 索引|只有实际活跃线程计字节，剩余线程不产生请求。复杂条件或带 else 的补零另审|
|展开的寄存器片段载入|refinements[origin] 写入 kind=fragment_reads、device_nodes、allocation、source_buffer、dtype、output_dtype、lines 和 loads。每个 loads 项含 load、register、address、lane_bytes、wait、consumer。可用 gtsim_sdk_fragments.serial_loads 解析后逐项核实|仅支持无谓词的单一展开标量 load→cast，每次零等待后读取，循环内地址按 Device TIR 逐 lane 求值。本轮假设外层 CTA/迭代只平移地址，须独立抽查首、中、尾。各 warp 独立，warp 内同址合并，warp 间重复进入 KVD|
|蝶形归约|refinements[origin] 写入 kind=butterfly、device_nodes 和 lines，覆盖 FP32 中性值初始化及每对 SHFL 和 ADD/MAX|核对 stride、span、XOR 距离、寄存器传递。跨 warp 或额外 TSM 交换不套用|
|除法、指数等|kind=vector，给出 device_nodes、lines、op、dtype=float32、path=normal_serial 及逐条 opcodes|重建正常路径的串行代价。分支、独立操作重叠、慢路径和掩码需要单独核查。rcp 使用 exp2 服务率属于假设|
|TSM 解包与精度转换|kind=conversion_issue，见 [校准说明](../../../docs/tile-calibration-evidence.md)|扣除已记 cast。额外 SIMD 发射数是估计，不能当成精确动态工作量|

每项都检查是否已有对应的 TIR 操作。先分清纯搬运、同时读取 TSM 和 GM 做运算、写回 GM 三类。不能看到 TSM 端口就推断方向。某类片段无可靠映射时保留未覆盖项，别用等效固定延迟填平差额。

## 3. 先检查，后预测

```sh
python scripts/gtsim_region.py "$BUNDLE" --inputs "$INPUTS" --kernel "$SYM" --model calibrated --profile "$PROFILE" --dsl-precision pasm --pasm-file "$ASM" --pasm-receipt "$RECEIPT" --require-pasm-coverage --validate-only --emit-region "$OUT/checked.json" --overview "$OUT/checked.md" --report "$OUT/checked.check.json"
python scripts/gtsim_sdk_review.py "$OUT/fast.json" "$ASM" --bundle "$BUNDLE" --checked "$OUT/checked.json" --receipt "$RECEIPT" --reports "$OUT/fast.check.json" "$OUT/checked.check.json" --out "$OUT/audit.json"
```

核对 comparison 中的差异、额外依赖和每个模板的汇编范围。对照报告绑定 DSL 哈希，直接改 JSON 后旧报告失效。只支持同一分块、同一地址集合的具体 region 对照。动态索引改变有效地址集合、参数化 family、手写整图或跨实现时，另按 L0–L6 做独立地址回放和边界审计，不绕过失败并宣称工具通过。

尤其注意三个等式。每次有效读取地址集合保持一致。warp 请求总字节允许高于去重字节，需要用实际 lane 证明重复次数。HBM 字节由各级命中和合并决定，不能从前两个量推断。额外机器指令仅增加执行量，不能增加原算子的有用 FLOP。

```sh
for mode in fast checked; do
  python scripts/gtsim_region.py "$OUT/$mode.json" --model calibrated --profile "$PROFILE" --report "$OUT/$mode.run.json"
done
```

回放前核对冻结哈希，回放后确认输入摘要和 profile 与检查时一致。若使用自定义 calibration 文件，四次调用都追加同一个参数。对比相同 kernel、grid、频率和热态口径，先给两个时间、实机和有符号误差，再解释方向。出现反向变化时检查各 FU 的 service cycles 和等待，保留两版结果。

输出中分列未确认的分支、寄存器存活、spill、物理目标地址、未计命令、真实设备二进制和计时边界。工具的 structural_checks_passed 只说明结构差异符合检查范围。参见 [四个存档案例](../../../docs/tile-sdk-review-results.md)。

## 4. 逐项复核手写版本

遇到误差归因、严格对齐、跨 origin 或手写整段计算时，在原有双版本审计后另存 strict.json。原来的回执只证明父版本声明的片段。保留父版本、PASM、输入和新 DSL 的摘要。

1. 从汇编的初始化、回跳条件、增量和设备源码独立证明机器循环次数。用 `scripts/gtsim_sdk_ledger.py` 的 `visits(lines, first, exit_line, loops)` 计算逐行访问权重。循环为 (首行, 回跳行, 次数)，行号从 1 起算。排除函数后的填充、自旋和其他符号。展开的循环不能再乘一次展开数。条件分支、掩码或 slow path 的访问权重只代表静态候选，单独列明正常路径及缺失的动态证据。
2. 从编译产物按序言、稳态和尾段分别推导每 CTA 的矩阵分型及操作数、逐 warp 读取序列、有效 lane、融合乘加、清零、归约、比较、转换和输出。逐个寄存器追踪读取、等待、使用和下一次发射，检查是否跨越语义区域。wait 可限制同一 warp 的下一组读取，不能直接改成全 CTA 屏障。对指令流中 pipe_flush 和被掩码的指令，只列出现次数和依赖，不能按出现次数乘一个猜测的固定周期。
3. 调用 `ledger(doc)` 按每 CTA 检查计算和带宽舍入前的工作，包含流水首段、稳态、尾段。用 `check_contract(parent, candidate, joined_reads)` 核对不变项。默认逐区域守恒，只有有证据时才传入成对的相邻只读区域 ID。移动读取时必须独立证明源只读、地址域不变、每个 warp 的 RAW 顺序和寄存器发布点，记录保留的保守依赖。此检查不证明运行时路径、数值、寄存器存活或占用率。
4. 对比每 CTA 的静态访问、每 warp 请求、全卡执行量及 HBM 计数。用独立推导值对账，不能把两版 DSL 共有的漏项当作通过。检查新 DSL 的 validate-only 报告、profile、缓存库、计费与有效 FLOP，再回放完全相同的输入。给出新增、消除、未覆盖的指令及剩余误差。仍有关键证据缺失的，只给诊断结果，不给精度背书。

### Interleaved ordinary copies with more than one device round

For one unrolled device origin with R unguarded rounds, use `pairs` in
**Device TIR round order** and `load_addresses` in that same order. Bind
each round separately with the generated source and destination offsets.
Set `lines` to the enclosing first load and last store. Shared waits are
allowed, shared payload instructions are not. The verifier replays the
PASM issue order, checks consumer thresholds and register identity, and
reconstructs per-warp TIR byte ranges. It does not prove symbolic register
address equivalence. A mismatched offset, mask, intervening branch or
unreviewed counter semantics must block promotion. Check scale loads and
execution-mask changes separately from copy coverage.

### Indexed reads

Pass the exact `--inputs tile_inputs.json` to `gtsim_sdk_review.py` for
indexed kernels. Keep the paired validation reports. An ordinary
`chunk_stream` can become an explicit per-warp DAG only if replaying
the PASM plan against the bound indices reconstructs the **entire**
replacement template, including edges, bytes and masks. Check the
generated source for the address arithmetic and active lanes separately.
The receipt and input hash bind the scenario, not real runtime indices.

### Separate indexed payloads from private address generation

Check the inventory's `private_candidates` against the generated source and stack metadata. Inspect `vmem.ld.*.ga.p`, thread-indexed stores, the register holding the stack base, the actual active mask, and the counter waits between index and payload. The inventory flags static candidates and cannot exclude other private operations. A source local array may be materialized in private memory without an allocator spill. Do not count each such operation as an HBM miss.

A successful indexed replay validates payload geometry and the modeled dependencies. It leaves the private route and cost open. Report those limits even if the predicted time is close. For a sensitivity run, preserve all payload operations, add explicit private traffic separately, verify the incremental bytes, and compare both variants under identical memory settings. Keep all-masked index groups separate from valid groups. A skipped payload alone does not prove the predicate's index load was skipped. Preserve all repeated zero writes to TSM. Do not transfer a full-mask estimate to a partially masked workload.
