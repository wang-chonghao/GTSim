# 2026-12-06：PPU1.7 80 CU / 20 CE GEMM L2 探索

采用 configs/ppu17/device.cfg：FP16 Cube 保持8192 FLOP/CU/cycle，
80 CU合计851.968 TFLOPS；HBM为6 TB/s。全卡LLC仍为2.6624 TB/s。
每CE四CU，每CE L2默认1.5 MiB。全部冷启动并计入最终HBM回写。

## 寻优与结果

完整4096³ GEMM，A/B FP16，累加与C为FP32，无量化、split-K或atomic。
完成8个候选；选出256×256×32分块，TSM/寄存器各4级预取，row-major CTA排列。
256 CTA，固定rank modulo 80，每CTA400 KiB寄存器、128 KiB TSM，每CU驻留1CTA。
默认容量359.167724 us，平均Cube忙率44.9148%；直接沿用1.5的K16/S8方案为367.837022 us。
这是这些候选中的最优值，不代表全局最优。80 CU下尾波上限为256/(80×4)=80%。

容量扫描冻结胜出DSL和映射，只改变每CE容量。完整10点见results/ppu17-80cu/capacity/RESULTS.md。
无L2为462.445424 us；1 MiB起稳定为359.167724 us，较无L2减少22.33%。
对应L2读命中率28.6194%，LLC读取量从1024 MiB降为730.9375 MiB。
无L2和1 MiB以上的HBM读取均为643.75 MiB，本例主要减轻的是LLC路径流量，
不是同等比例减少HBM流量。0容量不收L2服务/延迟，但保留CE返回与全卡互连约束。

新1.7默认容量比此前1.5最优402.500438 us缩短约10.77%，不是核数翻倍就耗时减半。
二者各自重新寻优、K分块不同，不能作为只改变CU数的严格单变量对照。
共享LLC带宽未增长，更多CU带来的并发不能突破它；缓存命中也受到固定CTA映射影响。
TSM AIU写入与Cube取数共用128 B/cycle仍是原模型假设，本轮没有修改。

## 验证与复现

7项builder测试通过；每次完整运行断言FLOP、读写量、所有CTA映射和完成量。
0容量检查确认无L2实例/服务；各容量仅local_cache_bytes有效值不同。
最佳完整复跑的cycles、缓存统计、资源服务、工作量及事件数全部一致。
见results/ppu17-80cu/runs/replay-check.json。没有进行实卡或SDK编译验证。

```powershell
python tests/cases/microarchitecture/ce_l2_gemm/tune_and_sweep.py --profile configs/ppu17/device.cfg --output build/NEW-80cu-run --workers 3
D:/miniconda3/python.exe tests/cases/microarchitecture/ce_l2_gemm/publish_80cu.py
```

发布脚本读取本轮固定目录build/ce-l2-ppu17-80cu；独立复现目录需相应修改来源。
寻优加扫描宿主用时1043.73秒（约17.4分钟）；完整复跑另约176.75秒，与扫描并行。
HTML为result/PPU17-80CU-CE-L2-GEMM-capacity.html，内嵌耗时和命中率SVG，支持离线复制。
旧39 CU PPU1.7及PPU1.5结果均保留。图中A5虚线为用户提供的TileSim仿真376.72 us，非实测。
