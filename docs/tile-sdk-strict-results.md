# DeepSeek V4.1 Flash · 四例 SDK 严格复核

使用 PPU 1.5、tile-calibrated-v1 与已有热态中位数。时间单位为 µs，最后一列是 (严格版 / 热态 − 1) × 100%。表内“严格版”指在上一版 PASM 回执基础上额外核对机器循环并手写修改的诊断 DSL。没有调节硬件参数，没有新增实测。

|用例|实卡热态|标准 DSL|上一版 SDK|严格版|误差|
|---|---:|---:|---:|---:|---:|
|Expert Up T32|422.2|84.39|155.34|157.22|−62.8%|
|Expert Up T256|514.4|109.48|320.74|379.55|−26.2%|
|Sinkhorn T32|7.8|2.37|3.22|3.84|−50.8%|
|Sinkhorn T256|8.1|4.81|3.35|3.97|−51.0%|

## Expert Up

- 独立核对机器循环。两版都是 158 次主体和两次尾段，与 DSL 的 79 × 2 + 2 相等。T32 的主体为 PASM 439–3260 行，T256 为 447–3271 行。每个 CTA 有 4 个 warp，每轮每 warp 有 5 条矩阵读取和 4 条 m16n16k32。每 CTA 共 2,560 条 warp MMA、41,943,040 矩阵 FLOP，矩阵通路 TSM 读 1,638,400 B。
- 每轮每 warp 的 16 次 B scale 和 2 次 A scale 依次读取。之前两组从同一时点开始。现在每个 warp 单独推进 18 次 load、等待及解码，再统一发布寄存器结果。按常规 E8M0 路径为每次读取补两次比较和一次移位，原 cast 保留。不同 warp 不强制串行。发布点仍有聚合近似。
- 每个输出元素在一轮中的 2 次乘和 1 次加落成 1 次乘和 1 次 FMA。每次临时矩阵结果由 MMA 直接写出，去掉对应清零计费，保留最终累加器初始化和所有原有完成边。每 CTA 保留 160 × 4,096 次乘、同量 FMA。T32 的 CU 0 SIMD 服务周期从 100,576 降至 98,944，新增工作和消除的开销部分抵消。
- 每轮不同 scale 地址共 160 B，分 warp 计请求 320 B，按全部线程逐次读合计 2,304 B。三者均不能直接当作 HBM 读量。每 CTA 全局读请求 542,720 B，输出 8,192 B。
- 按机器循环计算每 warp 有 7,198 处 pipe_flush、958 处 blksyn.defer 访问机会。未测动态停顿，掩码分支中的统计不能直接计作服务时间。FP4 解包仍使用抽样发射代价。实际寄存器存活、分支活跃掩码、尾段跨区域重排和标量控制未完全建模。

- T256 总时间增加 58.81 µs，CU 0 SIMD 服务从 402,304 降到 395,776 周期。全卡请求数都是 1,843,344，HBM 读均为 7,618,560 B，但缓存命中、调度顺序与依赖有变化。这里同时修改了多个因素，无法从两次总耗时分解出各自贡献。

## Sinkhorn

- 两个 shape 机器循环相同。计数器初值 0x13，第 719–842 行迭代 19 次。主体每个 warp 经过 38 处 pipe_flush，加上进入循环之前的两次主体除法，共有 40 次主体除法检查。加上入口两条 sigmoid 路径，完整内核静态展开有 42 处 pipe_flush 机会。后两条只在前四个线程参与的路径上，不能对所有线程统一计费。
- 每 CTA 两个 warp，主体按 threadIdx.x & 15 寻址。每个 warp 各计一次相同的 16 个数据和标量请求。全局读请求从 204 B 增至 272 B，TSM 按 warp 内相同地址合并的假设从 192 B 增至 256 B。三个输出合计 96 B。
- 补入输入乘加融合、两侧 sigmoid 正常路径、跨屏障的依赖、除法检查与循环回跳计算。计入 82 × 64 次 shuffle lane 操作、40 × 64 + 8 次倒数、64 + 8 次 exp2。主循环特殊值除法会跳往独立函数，尚无动态证据表明实际是否进入。标量 load 借用 KVD 路径，倒数使用 exp2 吞吐假设。

## 验证和复现

以校验包中的 index.json、各用例的 ledger.json、strict.check.json 和 strict.run.json 为准。原始 SDK 版回放与复核的版本差异见 docs/tile-sdk-review-results.md。严格版和标准回放使用相同模拟器实现摘要、设备配置和缓存库。严格版逐例核对 DSL 摘要、完整 accounting、输入输出访问域、矩阵操作数读量、有效 FLOP、迭代次数和原有依赖。向量指令融合与清零消除改变了操作个数，不能用变换前后的元素总数判断数学工作是否相同。

解压后在包根目录执行以下命令。GTSIM 指向本次工作区，CACHE_LIB 指向对应的本地缓存库。用例脚本只处理包中的四份冻结产物。复现前请复制一份目录，脚本会重新生成 strict.json 和 ledger.json。

```sh
export PYTHONPATH="$GTSIM/scripts"
python -B strict_cases.py expert_up_t32 expert_up_t256 sinkhorn_t32 sinkhorn_t256
case_dir=sinkhorn_t32
python "$GTSIM/scripts/gtsim_region.py" "$case_dir/strict.json" --model calibrated --profile configs/ppu15/device.cfg --cache-library "$CACHE_LIB" --validate-only --report "$case_dir/recheck.json"
python "$GTSIM/scripts/gtsim_region.py" "$case_dir/strict.json" --model calibrated --profile configs/ppu15/device.cfg --cache-library "$CACHE_LIB" --report "$case_dir/replay.json"
```

这些检查未证明本地 hgcc 产物与内网实卡二进制相同，也未实测分支频率、寄存器 spill 或等待周期。因此可以排除已检查的主要矩阵计数和读取数量错误，尚不能把剩余误差全部归给模拟器。
