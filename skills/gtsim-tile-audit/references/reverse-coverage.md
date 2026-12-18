# 从 SDK PASM 反查 Tile DSL

高精度模式先做[双版本回放前检查](sdk-dsl-workflow.md)和[私有访存检查](private-memory-audit.md)，再对最终 DSL 做本检查。普通快速筛选不增加输入。所有核对都在读取实机耗时前完成。

## 获取清单与执行检查

每个 kernel 和每份最终具体 DSL 单独建目录。用 validate-only 的确切输出，保存报告及父版本。手写派生版若新增私有分配，仍须独立验证原始地址集合、读写不变量和新分配。参数化 family 可以生成静态清单，报告会标记 `needs_concrete_cta_variants`。动态核对要先按实际输入展开，对动态路径不同的 CTA 分别核对，不能用一个 CTA 代表所有路径。

```sh
python scripts/gtsim_sdk_review.py "$FINAL" "$ASM" --inputs "$INPUTS" --reverse --out "$OUT/sites.json"
python -c "import json,sys;print(json.dumps(json.load(open(sys.argv[1],encoding='utf8'))['reverse']['plan_draft'],indent=2))" "$OUT/sites.json" > "$OUT/plan.json"
# 逐项填写 plan.json 后执行。输出名必须未被占用。
python scripts/gtsim_sdk_review.py "$FINAL" "$ASM" --inputs "$INPUTS" --reverse-plan "$OUT/plan.json" --require-reverse-coverage --out "$OUT/coverage.json" || exit $?
```

无外部输入且无动态索引时，两次都省略 `--inputs`。也可把最后两个检查选项加在带 `--checked` 的双版本命令中，此时绑定 checked。绑定包括函数名、bundle、PASM、最终 DSL 和输入的 SHA-256，压缩输入按解压内容计算。变动后重新提取草稿和复核，禁止仅换摘要。输出另存计划摘要。

- 退出 1 表示输入或计划非法，包括重复认领、错版本和交叉循环。先修正后重查。
- 强制检查退出 2 时已保存报告。允许诊断回放，不能宣称已对齐。缺证据保留缺口，不得按耗时反调工作量。
- 仅 `reverse.status=coverage_passed` 表示申报范围内通过。仍须人工复核掩码、寄存器来源、地址、缓冲寿命、指令语义、跨迭代依赖和二进制来源。脚本不自动证明这些事实，也不改写模拟器。

## 填写计划

保留草稿的 schema 和 identity。核对反汇编函数首尾及尾部自旋。按完整文件行号，从 1 起算。

1. `control_review` 写清楚循环初值、终止条件、warp 分工、谓词、运行输入和分支来源。`loops` 给出若干 `[循环标签行,回跳行,次数]`，可嵌套，不能交叉。已静态展开的指令不再乘展开数。直接回跳有漏报会阻断。间接跳转或不明条件必须保留 Uncertain。
2. 逐条查看清单的 `groups`。按同一机器循环、指令、路径、掩码和 DSL 去向分组。每组给唯一 id、精确 opcode、证据 reason、行号列表 sites 或闭区间 lines 二选一。区间内仅认领指定 opcode。每条 PASM、每个 DSL 操作实例只能认领一次。
3. `lanes` 按 warp 顺序列每次执行的有效线程数，未执行填 0。掩码随迭代变时改用 `mask_histogram`，每项为 `[有效线程数,出现次数]`，次数总和等于 CTA warp 数乘每个静态位置的机器循环次数。直方图对组内每条指令分别应用。全无效 KV 的前置索引读仍可能执行，必须拆组。
4. 从 `dsl_work` 取目标 key，可用 `regions`、`templates`、`ids` 列表缩小到特定区域、模板或操作。先按汇编独立计算，再对账。每条记录给出每 CTA 的执行量。内存用各范围字节乘 repeat，TSM 用端口字节，矩阵按每个有效完整 warp 的分型计算 2MNK，向量按有效 lane 和打包宽度计。不要把请求字节当作 HBM 字节。标准 TSM 端口没有方向字段，需人工核实读写。
5. 普通搬运分别核对 LD、ST 和依赖。直接异步与 AIU 都要给 `command`、`target`、`destination` 三个 selector，分别对应 copy_command、memory:分配名:read:l2、port:TSM。脚本检查命令数、两端字节及直接依赖。AIU 另从描述符确认 `bytes_per_issue`，一条 warp 命令计一次。复杂多对多拆分不能用一对一配对强行放行。
6. 在 `edges` 声明显式依赖，默认按同一区域内两组操作的顺序一一检查直接 depends。跨区域用 `scope="region"` 检查同 phase、距离 0 的 complete 边。wait 和 barrier 组用 `edges` 列出对应的依赖 ID。私有读必须给出消费者。检查具体等待门槛及寄存器传递后才可引用，不能任意找一条已有边。跨轮或间接依赖无法表达时保留缺口。

以下是虚构的双 warp 示例。机器循环为两轮，第二轮两组数据都无效。索引仍读 64 B，数据只读第一轮的 128 B。

```json
{
  "loops": [[10, 30, 2]],
  "control_review": "BB1_1 回跳一次。每个 warp 四个线程读取索引，第二轮跳过数据读取。",
  "groups": [
    {"id":"idx","opcode":"vmem.ld.b32.ga.p","sites":[12],"lanes":[4,4],"reason":"线程栈地址和索引布局已核对","target":{"key":"memory:private_idx:read:kvd"}},
    {"id":"wait","opcode":"s.wait","sites":[13],"reason":"vldcnt(0) 后地址计算使用返回值","edges":["address"]},
    {"id":"kv","opcode":"vmem.ld.b32x4","sites":[18],"mask_histogram":[[4,2],[0,2]],"reason":"逐项核对有效索引","target":{"key":"memory:global1:read:kvd"}}
  ],
  "edges": [{"id":"address","from":"idx","to":"kv","reason":"索引参与地址计算"}]
}
```

示例只展示几个字段。实际计划还要覆盖其余指令。若一个索引组没有对应消费节点，先拆分为掩码前、后独立路径并复核，不能删去谓词读来配平。

## 读报告

- Mapped 表示单个静态位置已核对，Aggregated 表示多条指令或多个 DSL 实例合计相符。两者都要同时看 edges。
- Ignored 限于有证据的零活跃位置，或写明具体原因并设置 `ignore=true` 的已识别标量、控制指令。不能忽略未知指令、访存、等待和同步。
- Unmapped 是尚无目标的指令，Mismatch 是工作量、路径或依赖冲突，Uncertain 是证据不足。三类均阻断。另查 `unclaimed_dsl_work` 防止 DSL 多计。
- 报告列出静态条数、候选访问次数、动态执行量、差值和缺边示例。每个算子保留原版和修正版报告，单列尚缺的证据。禁止用静态覆盖率替代预测精度。
