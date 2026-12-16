# 官方 DeepGEMM BF16 GEMM 的手写 DSL 复现

## 输入与来源

- 上游：<https://github.com/t-head/DeepGEMM-for-sail>，冻结提交 `5876d9b77cc134bf9fe399d72f7b4c6cba707d23`。
- 入口：`deep_gemm.bf16_gemm_nt(a, b, out)`，无额外 C、无外部调优 LUT、采用默认 adaptive selector。
- 本实验 shape：M=N=K=4096；A[M,K]、B[N,K] 连续 BF16，计算 A×Bᵀ，FP32 累加及输出。4096³ 是本实验选择的 shape，不声称来自官方默认测试列表。
- 使用 `configs/ppu15/device.cfg` 的 basic 模型、39 CU、1.3 GHz、每 CE 1.5 MiB L2、128 B/cycle/CU TSM 读写共享带宽。未修改硬件参数。
- `source/manifest.json` 保存相关官方源码的 SHA256；`source/LICENSE` 保留上游许可证。

## 分块与流水的来源

实际编译执行 `adaptive_tile_selector.hpp` 的纯 CPU 选择器。仅将依赖 Torch 的数学头替换为相同的整数 ceil_div；算法代码未改。输入 (4096,4096,4096,39)，输出：

```text
num_sms BM BN BK WM WN WK stages
39      256 256 64 64 64 64 4
```

`common_bf16.hpp` 的四个实测 shape 特例均不匹配本 shape，因此走该通用选择器。

官方实现的对应关系：

| 官方行为 | DSL 表达 |
|---|---|
| 4 级 AIU global→TSM；初始化填入四级 | 四个 load 区域；输入各走实际 L2/LLC/HBM 层次，A/B 分别写 TSM |
| 每 K=16 读下一组片段、执行本组 MMA | 聚合全部 warp 的 K=16 read/cube 节点，保留两份寄存器片段槽 |
| 每 K=64 的倒数第二个 MMA 后发出槽位补填 | load(s) 依赖上一周期 mma(s×4+2)，并等待最后一次读取释放该槽 |
| 累加器跨 K 反馈 | 串行 MMA 累加边 |
| persistent scheduler 的 M-pair swizzle | grid=[2,16,8]，Mtile=2z+x，Ntile=y；rank 连续对应官方 next_block_idx |
| 256 KiB TSM/CTA，因此 1 CTA/CU，启动 39 个 persistent CTA | 256 个输出 tile task，rank%39 固定 CU，逐 CU FIFO；保留每个 persistent CTA 的 tile 顺序 |
| K>2048，不启用下一输出 tile 的 prologue overlap | 完成当前输出 tile 后才开始下一个 tile |
| FP32 寄存器累加器直接写 global | 一次 KVD 路径全局写，无 FP16 cast，无输出 TSM staging |

实际物理 CTA 是 39 个；DSL 报告的 256 CTA 是展开后的输出 tile task，不可混淆。

## TSM 流量与寄存器核对

256×256 输出 tile 分成 4×4 个 warp tile，各 warp 计算 64×64。
每个 K=16 步，每 warp 加载四个 A 片段、四个 B 片段。每片段 32 lanes×4 registers×4 B=512 B。

- 每步 S2R 逻辑读取：16 warps×8 fragments×512 B = 64 KiB。
- 不重复的 A/B 数据只有 16 KiB，故指令操作数读取量为唯一数据的 4 倍。
- 全 kernel AIU 输入 1 GiB，TSM 写入 1 GiB，S2R 读取 4 GiB，输出 64 MiB。
- 寄存器：256 KiB FP32 累加器 + 128 KiB 双缓冲片段 + 16 KiB 控制量估计 = 400 KiB/CTA。
- TSM：4×2×(256+256)×64 = 256 KiB/CTA。

**关键建模边界：** 当前 GTSim 把 `tc02.ldmatrix.swzl` 的逻辑读取字节都放在普通 128 B/cycle TSM 共享端口。源码能够证明读取指令及逻辑字节，不能证明硬件物理 bank 流量、跨 warp 广播能力或矩阵专用读取吞吐。不要把这一假设下的结果当作官方实卡性能。

`--unique-read` 仅做诊断：所有其他条件相同，将每 K=16 的重复读取合并为 16 KiB。它不是已经验证的硬件机制，也不是官方源码的真实读取计数。

## 核验与近似范围

`audit.py`：检查完整输出域 16,777,216 个元素恰好写一次，全部 tile 的官方 swizzle 对应，完整工作量 137,438,953,472 FLOP、实际地址及输入输出字节。对全部 256 个 tile 的四角共 1024 个输出，按 DSL 地址及 K=16 次序数值重建；使用 BF16 可精确表示的小整数，FP32 累加，最大绝对误差 0。

这不是全浮点随机输入/实卡编译验证。寄存器控制开销尚无编译报告；没有模拟 warp 指令发射、barrier 指令开销、TSM bank 粒度和编译器寄存器移动。RAW、WAR、WAW 与槽位回收由 Program 验证。聚合模型没有强制每个 warp 的下一次 S2R 发射先于当前 MMA 发射，因此可能隐藏真实指令发射限制。末尾无用的下一 K 片段预读被省略。

## 复现

在仓库根目录运行（Linux/WSL 可用已有 C++ 编译器）：

```bash
g++ -std=c++17 -O2 tests/cases/microarchitecture/official_bf16_gemm/source/selector_standalone.cpp -o /tmp/gtsim-bf16-selector
/tmp/gtsim-bf16-selector
g++ -std=c++17 -O3 -shared -fPIC src/region_cache.cpp -o /tmp/gtsim-bf16-cache.so
python3 tests/cases/microarchitecture/official_bf16_gemm/run.py --output tests/cases/microarchitecture/official_bf16_gemm/results/source --cache-library /tmp/gtsim-bf16-cache.so
python3 tests/cases/microarchitecture/official_bf16_gemm/run.py --unique-read --output tests/cases/microarchitecture/official_bf16_gemm/results/ideal-read-reuse --cache-library /tmp/gtsim-bf16-cache.so
python tests/cases/microarchitecture/official_bf16_gemm/audit.py
```

`audit.py` 需要 NumPy。仿真不需要 PPU、TileLang 或 Torch。每个输出目录保存独立 DSL、完整 profile、placement、report、进度及 CTA 0/39/234 的服务流水。

结果见 [RESULTS.md](RESULTS.md)。与旧 402.50 μs 手写 GEMM 对照时，注意旧方案为 FP16、B[K,N] 布局，且 TSM 操作数只计唯一数据；并不是同源码的公平实现排名。
