# PPU 1.7：80 CU 探索配置

2026-12-06 按用户要求改为 80 CU、20 CE、4 CU/CE，频率仍为 1.3 GHz。
用于 basic tile，拓扑是探索假设；arch=ppu15 仅表示兼容现有 IR/模型。

| 组件 | 单 CU 每周期 | 整卡实际峰值 |
|---|---:|---:|
| Cube FP16/BF16 | 8192 FLOP（保持1.5） | 851.968 TFLOP/s |
| Cube FP8 | 24519.2307692308 FLOP | 2550 TFLOP/s |
| Cube FP4 | 49038.4615384615 FLOP | 5100 TFLOP/s |
| Vector FP16/BF16 | 256 元素 | 53.248 TFLOP/s FMA |
| Vector FP32/TF32 | 128 元素 | 26.624 TFLOP/s FMA |
| Vector FP64 | 32 元素 | 6.656 TFLOP/s FMA |

FP16 Cube 与 Vector 保持原单 CU 能力，分别比提供的约850、53 TFLOP/s
高0.23%、0.47%，不为消除规格舍入差异而改变单核。BF16 Vector 继续采用
此前约定的 FP16 同吞吐假设（1.5 原文件 BF16 fallback 并非256）。
FP8/FP4 的单 CU 吞吐提高约49.65%，以精确匹配整卡峰值。
FP32/TF32 Cube 保持4096 FLOP/CU/cycle。分型保持1.5，basic模型按
2*m*n*k/peak 得到有效II，低精度约0.668223周期；不表示单指令完成延迟。

## 存储和互连

2026-12-16 同步 PPU 1.5 的单 CU TSM 带宽假设。矩阵读为 512 B/cycle，
通用读写和 AIU 写入为 256 B/cycle。两类访问仍共享 TSM 资源。
这些带宽沿用 PPU 1.5 的参数，尚无 PPU 1.7 实测验证。

HBM 仍为 216 GiB、6000 GB/s。TSM 容量和延迟、KVD 与寄存器配置不变，
实例数随CU增加；L2保持每CE 1.5 MiB及原服务率，现在共20个实例。
全卡 LLC仍32 MiB、2048 B/cycle（2.6624 TB/s），没有按核数自动扩容或提速。
SFU、转换、整数等未知参数保留原单核值。

## 历史结果及使用

旧39 CU配置、README及来源记录保留在 history/39cu-20261202/。
已有HTML和仿真结果没有重跑，仍对应其归档profile，不代表新80 CU配置。
provenance.json 记录当前文件哈希、相对1.5的完整修改键及整卡算力。
本配置仍仅供 basic tile；legacy/warp 的原Cube II未按1.7调整。

```powershell
python scripts/gtsim_region.py workloads/regions/elementwise.json --model basic --profile configs/ppu17/device.cfg --report build/ppu17-80cu-elementwise.json
```

使用TileLang bundle时同样显式传入 --profile configs/ppu17/device.cfg。
