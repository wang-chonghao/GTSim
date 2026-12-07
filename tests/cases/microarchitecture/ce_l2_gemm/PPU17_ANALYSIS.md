# PPU 1.7：先寻优实现，再固定实现扫描 L2

本实验使用 `configs/ppu17/device.cfg`，不修改硬件参数。FP16 Cube 为 850 TFLOP/s、HBM 为 6 TB/s / 216 GiB；39 CU、每 CE 最多 4 CU、1300 MHz、512 KiB 寄存器/CU、256 KiB TSM/CU，以及缓存/TSM 带宽与时延仍按该配置继承自 1.5。

## 寻优与冻结

对完整 4096³ FP16 输入、FP32 累加/输出 GEMM，在默认 1.5 MiB L2/CE 下运行八个候选，比较 BK=16/32/64/128、TSM 与寄存器缓冲数量、取数顺序及 CTA 映射。全部候选保留输入、输出、TSM 写入和读取、累加反馈及最终 HBM 排空。

最优已测候选是 `carry-ppu15-k16-s8r8`：256×256×16 分块，8 个 TSM 槽和 8 个寄存器操作数槽；每 CTA 占 400 KiB 寄存器、128 KiB TSM，每 CU 驻留一个 CTA。完整耗时 **393.868703 µs**，Cube 平均忙率 **41.052484%**。它与 1.5 的最优分块相同，但经过了 1.7 的独立全尺寸候选比较。

[候选结果及原始输入](results/ppu17-tuning/RESULTS.md)；[离线寻优表](../../../../result/history/ppu17-39cu/PPU17-GEMM-cube-utilization.html)。最优选择和所有候选资源预算保存在该结果目录的 `selection.json` / `candidates.json`。

容量扫描固定此实现、profile、CTA 映射及冷启动方式，只改变 L2 容量。默认容量复用寻优中完全一致的完整运行，其余容量重新运行；不针对每个容量重新寻优。结果见 [容量表](results/ppu17-optimized-sweep/RESULTS.md) 和 [离线双图](../../../../result/PPU17-CE-L2-GEMM-capacity.html)。

## 为什么 1.7 的 Cube 忙率低于 1.5

同一算法总 FLOP 为 137,438,953,472。1.7 的全卡理想 Cube 服务时间是约 161.69 µs；忙率分母仍为含供数和输出收尾的整个 kernel 时间。更高的 Cube 峰值没有同时提高本 profile 的 TSM 服务率。

以当前每个 256×256×16 K tile 为例：

- A+B 为 16 KiB；写 TSM 一次、读一次，共 32 KiB。
- 128 B/cycle/CU 共享端口需要 **256 周期**服务。
- Cube 工作为 2,097,152 FLOP；在 1.7 的每 CU 峰值下需要约 **125.09 周期**。
- 因而即使所有延迟、首尾与不均衡都消失，此分块的 Cube 忙率也受 TSM 限制在约 **48.86%**。

全矩阵 256 CTA 分配到 39 CU，最多的 CU 有 7 个 CTA。该 CU 的 TSM 总服务至少需要 458,752 周期，约 **352.886 µs**。由此得到这版固定分块/映射的全卡平均 Cube 忙率上限约 **45.82%**；本次仿真 41.05% 尚包含启动、共享资源等待及输出收尾。该上限只针对当前 DSL 的 TSM 流量契约，不是 PPU 1.7 真机的普遍上限。

## M/N 分块筛选边界

本轮搜索限定为当前 builder 支持的、能整除 4096 的均匀 M/N 分块，不引入 split-K、原子、尾块 padding、累加器 spill 或新硬件通路。

FP32 累加器、16 KiB 辅助寄存器及操作数缓冲共同约束分块面积。满足容量的整除分块中，256×256 的 TSM 复用最好。仅按全卡 TSM 总服务量计算的乐观时间下界为：

| M/N 分块 | TSM 服务时间下界 |
|---|---:|
| 256×256 | 330.912 µs |
| 512×128 或 128×512 | 413.639 µs |
| 256×128 或 128×256 | 496.367 µs |

后两类即使完全隐藏其他工作，也已经慢于已完成的 393.869 µs 候选，因此按下界剪枝。更大面积的整除分块不能容纳当前寄存器预算。这里不是对非整除分块、不同操作数复用算法或所有可能 DSL 的全局最优证明。

## 复现

```sh
python tests/cases/microarchitecture/ce_l2_gemm/tune_and_sweep.py \
  --profile configs/ppu17/device.cfg \
  --output build/ce-l2-ppu17-reproduce --workers 4 \
  --cache-library build/ce-l2-gemm/gtsim_region_cache.so
```

输出目录应是新目录。脚本先完成八个候选，再保存 `selection.json` 并自动冻结最优实现，最后运行十档容量。每档输出含完整 DSL、配置、映射、源码 hash 和原始报告。WSL 可附加 `--source-commit <git rev-parse HEAD>`；不传原生库可使用 Python 参考缓存。

