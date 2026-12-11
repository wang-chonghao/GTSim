# ISSUE 17 · PASM 搬运专项校验

目标是判断实际机器码的搬运路径、地址和并行度是否已被 Tile DSL 保留。由 agent 主动查找编译产物、生成或复核映射回执并运行校验。把工具状态和独立审计结论分别记录。结构校验通过、覆盖字节为 100% 或时间接近实机都不能代替本检查。

## 1. 绑定同一次构建

按 kernel 符号分别收集源码、实参、双层 IR bundle、生成的设备代码、SDK 命令及日志、最终 PASM、资源报告。对照 bundle 的 provenance、实际构建记录及回执，检查目标架构、TileLang 提交、pass 配置、SDK 版本、优化级别、fast math、宏、dtype、shape、线程和流水级数。显式核对字符串型 options 及字典型 options.sdk 与 options.tilelang。多个架构开关冲突时查最终生效值。缺少同次构建证据标为未验证，存在冲突判失败。

复用回执前核对 bundle_sha256 和解压后原始 PASM 字节的 SHA-256。若有最终二进制，反汇编比对关键指令、操作数、等待和循环。离线复编与实机二进制的匹配程度单列。不要根据文件名、默认参数或同一 shape 认定匹配。

## 2. 由 agent 建立映射

先检查当前分支的 scripts/gtsim_region.py --help、scripts/gtsim_copy_waits.py 和 configs/compiler-evidence/ 中同 schema 样例。没有校准入口时继续静态核对，注明无法完成 PASM DSL 回放。不要跨分支套用参数。

1. 从 Semantic TIR 枚举 GM → TSM 的所有 origin，按 Device TIR 的 device_nodes 追到设备源码和 PASM 的函数及行号。用源码定位、基址、地址增量、循环次数和实际消费者交叉核实。分别标识序言、稳态、尾块、掩码与分支。一个 origin 无法唯一定位时保留缺项。
2. 识别 sync 的 vmem.ld → 寄存器 → tsm.st、async 的 vmem.ld.tsm、aiu 的 vmem.aiu.ld.tsm。优先匹配完整指令族。直接写入另查描述符、提交、等待、消费及槽位复用。只验证路径时不要声称已恢复等待排布。
3. 没有现成回执时在本次输出目录按当前解析器生成 JSON。按 kernel 和 origin 记录经审核的 PASM 区间（原文件从 1 开始，含首尾）、kind、device_nodes。普通搬运另记 allocation、warps、rounds、lane_bytes、逐条 load_addresses 和夹杂的 unrelated_loads。为每个排除项说明理由。仅在有依据时声明有序退休、满块分支等假设。保留原始汇编，不能删掉不认识的行或复制其他用例的行号。

## 3. 独立检查三处易漏错误

| 项目 | agent 必须实际核对的证据 | 不能通过的例子 |
|---|---|---|
| TSM 目的地址 | 从 TIR 独立展开 CTA、warp、lane、轮次、槽位对应的源和目的字节区间，按实际布局、swizzle、偏移及掩码还原 PASM 写入。比较每个有效元素的来源、落点、出现次数及读取它的消费者。区分补零、合法广播、覆盖前已消费的槽位复用。 | 预期写入两个不同位置，实际两次都写同一地址。总字节相等仍失败。 |
| 寄存器依赖 | 追踪寄存器范围与子寄存器的最近定义到所有使用点，包括下一笔 load 的地址、store 的地址和数据、索引计算及谓词。检查间接 RAW、覆盖前最后一次读、wait 和跨轮回边。逐条列出同组 load 可以独立发射的依据。 | 第一笔读回 R0，下一笔用 [R0] 或由 R0 算出的地址。DSL 将两笔并发则失败，即使写回不同寄存器。 |
| SDK 参数 | 用同次构建日志核对第 1 节参数。交叉比对真实命令、回执及产物，尤其检查字典内嵌的 SDK 参数。 | 回执顶层是 ppu_15，options.sdk 却指定 -arch=ppu_17 -O0。即使工具接受也判失败。 |

优先用小脚本全量枚举有限的线程和轮次，保存检查脚本与首个反例。大网格可证明重复块仅整体平移后验证每类代表与所有边界。只做抽样就写明范围。DSL 未显式保存目的区间时，用设备 IR、实际汇编、TSM 分配和消费关系补证，不能从源地址正确推断目的地址正确。

## 4. 恢复并核验等待

按 warp 跟踪在途读取，包括交错的 mask、索引和 spill。无关读参与计数，不计入该 Tile 的有效字节。按目标指令语义解释 vldcnt(n)，非零阈值不能直接当作并发数。若有序退休、跨分支状态或部分完成无法证明，标出未确认的组。遇到真实依赖但 DSL 缺边时报告具体生产者和消费者，不能用调整带宽来补偿。

核对每轮 store 等待本轮数据就绪、后续 load 只等待实际要求的完成事件、独立 warp 不被额外串行化。核对首尾组与外部消费者，保留异步提交、双缓冲覆盖边界。不要将寄存器复用直接解释成必须等待上一次 TSM store 完成。

## 5. 双模式验证与结论

在仓库根目录执行。下例使用 Bash，变量是本次实际路径，OUT 为新建的独立输出目录。按需在两次调用中追加相同的 --inputs、--kernel 和 --profile。

```bash
set -eu
mkdir -p "$OUT"
python scripts/gtsim_region.py "$BUNDLE" --model basic --dsl-precision standard \
  --validate-only --emit-region "$OUT/std.json" --report "$OUT/std-check.json"
python scripts/gtsim_region.py "$BUNDLE" --model basic --dsl-precision pasm \
  --pasm-file "$ASM" --pasm-receipt "$RECEIPT" --validate-only \
  --emit-region "$OUT/pasm.json" --report "$OUT/pasm-check.json"
```

对照两份 DSL 的 grid、计算量、读写次数、源地址多重集、TSM 写入量、外部依赖及每个 warp 的组内和组间边。family 要展开实际分域核对，不能只看顶层摘要。核对 analysis.copy_calibration 的 sync_bytes、covered_bytes、origins、reason 和各组地址。未标注的 Q 不随已校准的 K/V 自动通过。纯 AIU 的 not_applicable 仅表示没有普通搬运需要分组。

在本次结果目录保存审计记录，每个 kernel / origin 一行，包含类型、设备节点、PASM 行号、输入与目的范围、等待依据、DSL 对应边、工具状态、agent 结论和未覆盖原因。附输入与证据哈希、实际命令和反例。

- **通过**：相关路径和依赖已证实，才可将该范围用于高精度归因。去掉 --validate-only，换独立输出路径，按相同 profile 回放完整网格。
- **部分或未验证**：列出缺项、影响范围和可继续验证的部分。允许标注清楚的诊断回放，不能把缺证据的候选作为高精度最优。
- **失败**：隔离错误映射或缺边的候选。修复后重新生成受影响产物并复核。不要改写原始证据或仅把回执状态改为通过。
