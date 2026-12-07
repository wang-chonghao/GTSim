"""Archive and compare completed GEMM implementations at identical hardware settings."""
import argparse
import html
import json
from pathlib import Path
import shutil
import sys
from string import Template

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/"scripts"))
from gtsim_region_model import Profile


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories",type=Path,nargs="+")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--html",type=Path,required=True)
    parser.add_argument("--profile",type=Path,default=ROOT/"configs/ppu15/device.cfg")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    hw=Profile(args.profile,model="basic")
    device=hw.values["name"].split(" (",1)[0]
    cus=hw.count("cu_count")
    peak=float(hw.values["tile_peak.cube.float16.float32"].split()[0])*cus*hw.rate("core_frequency_mhz")/1e6
    tsm=hw.rate("shared_bytes_per_cycle")
    default_kib=hw.count("local_cache_bytes")//1024
    rows=[]
    for directory in args.directories:
        summary=json.loads((directory/"summary.json").read_text())
        report=json.loads((directory/f"l2_{default_kib}KiB.report.json").read_text())
        cfg=Profile(directory/f"l2_{default_kib}KiB.cfg",model="basic")
        assert cfg.values==hw.values, f"hardware changed: {directory}"
        assert summary["shape"]==[4096]*3
        assert report["accounting"]["work"]["useful_flops"]==2*4096**3
        assert report["accounting"]["work"]["requested_bytes:write"]==4096**2*4
        assert not report["accounting"]["register_budget"]["capped"]
        doc=json.loads((directory/"gemm.region.json").read_text())
        bm,bn,bk=summary["tile"]
        # Prove row-major addresses from the DSL, including older manifests
        # that did not record a layout label.
        assert doc["views"]["A"]["ranges"]==[[r*4096*2,r*4096*2+bk*2] for r in range(bm)]
        assert doc["views"]["B"]["ranges"]==[[r*4096*2,r*4096*2+bn*2] for r in range(bk)]
        reads=2*4096**3*(1/bm+1/bn)
        assert report["accounting"]["work"]["requested_bytes:read"]==reads
        assert report["accounting"]["work"]["bytes:TSM"]==2*reads
        assert report["experiment"]["actual_placement_verified"]
        cube=sum(v for k,v in report["physical_service_cycles"].items() if k.endswith(":CUBE"))
        busy=cube/(cus*report["cycles"])
        record=dict(case=directory.name,tile=summary["tile"],stages=summary.get("stages",2),
                    register_stages=summary.get("register_stages",summary.get("stages",2)) if summary.get("operand_pipeline") else 0,
                    placement=summary["placement"],microseconds=report["microseconds"],cube_busy=busy,
                    register_kib=doc["cta"]["register_bytes"]/1024,tsm_kib=doc["cta"]["tsm_bytes"]/1024,
                    resident_ctas=report["accounting"]["resident_ctas_per_cu"],
                    llc_read_mib=report["memory_stats"]["bytes:LLC:read"]/1024**2,
                    hbm_read_mib=report["memory_stats"]["bytes:HBM:read"]/1024**2,
                    host_seconds=report["experiment"]["host_seconds"],input_sha256=summary["input_sha256"])
        rows.append(record)
        dest=args.output/directory.name
        dest.mkdir(exist_ok=True)
        for name in ("summary.json","gemm.region.json","placement.json","base.cfg",f"l2_{default_kib}KiB.cfg",f"l2_{default_kib}KiB.report.json"):
            source=directory/name
            if source.resolve()!=(dest/name).resolve(): shutil.copy2(source,dest/name)
    best=min(rows,key=lambda r:r["microseconds"])
    payload=dict(hardware_profile_sha256=hw.sha256,shape=[4096]*3,best=best["case"],records=rows,
                 device=device,busy_definition=f"sum(CU Cube pure service cycles) / ({cus} * kernel cycles); includes output drain in kernel time")
    (args.output/"comparison.json").write_text(json.dumps(payload,indent=2)+"\n")
    lines=[f"# 固定 {device} 参数：GEMM 实现优化", "", f"4096³ FP16 输入、FP32 累加/输出。硬件参数完全一致，TSM 读写共享 {tsm:g} B/cycle/CU，L2 {default_kib/1024:g} MiB/CE。", "", "| 实现 | tile M×N×K | TSM/寄存器槽数 | 耗时 µs | Cube 平均忙率 | 寄存器/TSM KiB |", "|---|---|---|---:|---:|---:|"]
    table=[]
    for r in rows:
        tile="×".join(map(str,r["tile"]))
        lines.append(f'| {r["case"]} | {tile} | {r["stages"]}/{r["register_stages"]} | {r["microseconds"]:.3f} | {r["cube_busy"]:.2%} | {r["register_kib"]:g}/{r["tsm_kib"]:g} |')
        table.append(f'<tr><td>{html.escape(r["case"])}</td><td>{tile}</td><td>{r["stages"]}/{r["register_stages"]}</td><td>{r["microseconds"]:.3f}</td><td><meter min="0" max="1" value="{r["cube_busy"]}"></meter> {r["cube_busy"]:.2%}</td><td>{r["register_kib"]:g}/{r["tsm_kib"]:g}</td></tr>')
    lines += ["",f'最优已测候选：`{best["case"]}`。不是全局最优证明。',"", "没有改变硬件带宽、容量、时延或算力；没有删去 TSM 读取、累加器反馈、输入/输出或最终 HBM 排空。TSM 读写共享同一预算的假设仍保留。手写性能 DSL 尚不等同于 SDK 验证过的实际内核。", "", "原始容量扫描继续保留在 extended-sweep，不应用这些优化结果替换原来的容量曲线。"]
    (args.output/"RESULTS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    content=Template('''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>$device GEMM Cube 利用率优化</title>
<style>body{font:16px system-ui;margin:36px;color:#193047;background:#f6f8fb}main{max-width:1200px;margin:auto}table{border-collapse:collapse;width:100%;background:white}th,td{padding:12px;border-bottom:1px solid #ddd;text-align:left}th{background:#e5edf6}meter{width:90px}p{line-height:1.7}.note{padding:16px;background:#fff3d9}</style>
<main><h1>$device：固定硬件参数，提高 GEMM Cube 忙率</h1>
<p>4096×4096×4096 · FP16 A/B · FP32 累加及输出 · $cus CU · $peak TFLOP/s · TSM 读写共享 $tsm B/cycle/CU · L2 $l2 MiB/CE。全部冷启动，包含最终输出排空。</p>
<table><thead><tr><th>实现</th><th>tile M×N×K</th><th>TSM/寄存器槽数</th><th>耗时 µs</th><th>Cube 平均忙率</th><th>寄存器/TSM KiB</th></tr></thead><tbody>$table</tbody></table>
<h2>实现变化</h2><p>将 TSM 读取和 Cube 拆成独立区域。load(k) 等待 TSM 槽释放，read(k) 等待该块载入及寄存器槽释放，Cube(k) 等待 read(k) 和 Cube(k−1)。读完操作数即可复用 TSM，不再等到 Cube 算完。</p>
<p>TSM 与寄存器采用各自的环形缓冲；全部缓冲计入 CTA 容量。不同候选仅改变分块、缓冲数量、取数顺序和 CTA 映射，硬件参数逐项一致。总 FLOP 和唯一输出字节不变；增大 M/N 分块可减少跨 CTA 重读。</p>
<p>忙率 = 各 CU 的 Cube 纯服务时间之和 ÷ $cus ÷ kernel 总时间。尾波不均衡、供数等待和输出排空均计入总耗时；更高的 Cube 峰值不代表缓存或 TSM 带宽同步提高。</p>
<p class="note">这是手写性能 DSL 的实现对照，不是实卡数据或 SDK 编译产物。额外寄存器按 FP16 存储字节计入，尚无编译器寄存器报告。保留了 AIU 写入与 Cube 取数共用 TSM 带宽预算的原假设。较慢候选同样列出；原始 L2 容量扫描保持不变。</p></main></html>''').substitute(
        device=html.escape(device),cus=cus,peak=f"{peak:.2f}",tsm=f"{tsm:g}",l2=f"{default_kib/1024:g}",table="".join(table))
    args.html.write_text(content,encoding="utf-8")
    print(json.dumps(best,indent=2))


if __name__=="__main__": main()
