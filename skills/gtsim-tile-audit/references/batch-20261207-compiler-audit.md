# 2026-12-07：按新流程复核 GEMM 证据

## 旧手写 256×256×16 / S8R8

- 语义/总FLOP未因此被推翻，但16-warp实际映射的逻辑矩阵读与寄存器资源检查为 **fail**。
- 唯一A+B每K16为16KiB，实际各warp片段合计64KiB；8槽加累加器至少768KiB，超过512KiB/CU。
- 原约402.5µs保留为历史模型结果，不能再作为该映射下已落地实现的最佳时间。
- 这不是宣称所有8-stage算法不可实现；更改线程/片段分工需重新推导并编译。

## 新 native K64/TSM2、K16/register2

- 绑定PPU-benchmark `29590af`，FP16/BF16两种构建；契约见 `tests/cases/microarchitecture/ce_l2_gemm/aligned_native_contract.json`。
- 离线编译和已覆盖的PASM操作数核对 **pass**：每warp每K64有32 matrix-load、64 MMA，每片段4个消费者；无普通global-load回退、无spill、200 vregs/thread。
- 16 warp、400KiB寄存器、128KiB TSM；全算子1GiB逻辑输入、1GiB TSM写、4GiB矩阵读、64MiB输出，与新DSL统计一致。
- 地址映射、工作量和缓冲复用的5项CPU检查 **pass**；这不等于实卡数值检查。
- 实卡数值/同binary时间 **pending**。内网旧613.4µs属于另一TileLang内核，不用于新版本精度百分比。
- K16聚合完成点仍比PASM片段交错粗；128B/cycle共享TSM预算仍待校准，不能据此声称周期级对齐或物理参数正确。
- 完整仿真FP16/BF16均1043.194µs，独立档案 `ce_l2_gemm/results/native-aligned-20261207/`；新旧同时涉及工作量修正和实现变化，不拆出无证据的单项贡献。

## skill 验证

- `skill-creator/scripts/quick_validate.py` 对审计及寻优两份skill均通过。
- `compiler-regressions.md` 覆盖上述已发生错误、低层融合/删除、计数单位、微基准和证据过期情形。
- 已有 `audit_aligned_native.py` 实际检查四个编译内核的片段消费者与资源；不将该特定解析器推广为任意ISA的通过凭证。
- 未新增能自动证明任意DSL语义正确的工具，也未将编译成功包装为这种证明。
