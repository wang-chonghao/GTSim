"""Plot the archived capacity sweep without running the simulator."""
import argparse
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator
from metrics import gemm_mfu


def plot_mfu(summary, profile, output):
    metrics=gemm_mfu(summary,profile)
    rows=metrics['records']
    device=summary.get('device_name',profile['name']).split(' (',1)[0]
    fig,ax=plt.subplots(figsize=(12,6.8),facecolor='white')
    fig.subplots_adjust(left=.095,right=.96,top=.79,bottom=.19)
    fig.text(.095,.935,f'{device}：L2 容量与 GEMM MFU',fontsize=21,weight='bold',color='#203040')
    fig.text(.095,.875,' × '.join(map(str,summary['shape']))+' GEMM · FP16 输入 / FP32 输出 · 固定实现与硬件峰值',fontsize=11,color='#566779')
    fig.text(.095,.83,f"MFU = 2MNK /（kernel 时间 × {metrics['peak_tflops']:.4f} TFLOPS）",fontsize=11,color='#566779')
    ax.plot([r['l2_kib']/1024 for r in rows],[r['mfu']*100 for r in rows],color='#2368a2',lw=2.5,marker='o',ms=5)
    ax.set(xlim=(-.04,4.08),ylim=(0,100),xlabel='每 CE 的 L2 容量（MiB）',ylabel='MFU（%，越高越好）')
    ax.set_xticks([0,.5,1,1.5,2,2.5,3,3.5,4]);ax.grid(axis='y',color='#dfe6ec')
    ax.spines[['top','right']].set_visible(False)
    default=int(profile['local_cache_bytes'])//1024
    for kib,xy in [(0,(.04,.55)),(default,(.38,.95)),(4096,(.76,.67))]:
        row=next((r for r in rows if r['l2_kib']==kib),None)
        if row:
            label='无 L2' if not kib else f'{kib/1024:g} MiB'
            ax.annotate(f"{label}：{row['mfu']:.2%}",(kib/1024,row['mfu']*100),xytext=xy,textcoords='axes fraction',
                        fontsize=11,color='#2368a2',arrowprops=dict(arrowstyle='-',color='#2368a2',lw=.8))
    fig.text(.095,.09,'完整 kernel 时间包含最终写回；MFU 使用有效 FLOP，不以忙率计数反推。',fontsize=10,color='#566779')
    fig.text(.095,.045,'本例无分型 padding，Cube 按峰值服务，因此 MFU 与 Cube 平均忙率数值相同。',fontsize=10,color='#566779')
    for ext in ('png','svg'):fig.savefig(output.with_suffix('.'+ext),dpi=180,facecolor='white')
    plt.close(fig)


def plot_hit_rate(summary, profile, rows, output):
    """Effective-read-byte hit ratio; a bypassed cache has no hit ratio."""
    valid=[r for r in rows if r["l2_read_hit_rate"] is not None]
    if not valid:
        return
    blue,green,gray="#2368a2","#198463","#566779"
    device=summary.get("device_name",profile["name"]).split(" (",1)[0]
    shape=" × ".join(map(str,summary["shape"]))
    tile=" × ".join(map(str,summary["tile"]))
    fig,ax=plt.subplots(figsize=(12,6.8),facecolor="white")
    fig.subplots_adjust(left=.095,right=.96,top=.81,bottom=.18)
    fig.text(.095,.935,f"{device}：L2 容量与读命中率",fontsize=21,weight="bold",color="#203040")
    fig.text(.095,.875,f"{shape} GEMM  ·  {tile} 分块  ·  同一实现、固定 CTA 映射、冷缓存",fontsize=11,color=gray)
    fig.text(.095,.835,"统计口径：全体 CE 的 L2 命中字节之和 ÷（命中字节 + 缺失字节）之和",fontsize=10,color=gray)
    ax.plot([r["l2_kib"]/1024 for r in valid],[r["l2_read_hit_rate"]*100 for r in valid],
            color=blue,lw=2.5,marker="o",ms=5)
    top=max(10,math.ceil(max(r["l2_read_hit_rate"] for r in valid)*10)*10)
    ax.set(xlim=(-.04,4.08),ylim=(0,top),xlabel="每 CE 的 L2 容量（MiB，线性刻度）",ylabel="L2 读命中率（%，按有效字节）")
    ax.set_xticks([0,.5,1,1.5,2,2.5,3,3.5,4])
    ax.grid(axis="y",color="#dfe6ec",lw=.8)
    ax.spines[["top","right"]].set_visible(False)
    ax.tick_params(colors=gray)
    default_kib=int(profile["local_cache_bytes"])//1024
    by_capacity={r["l2_kib"]:r for r in valid}
    for kib,position,label,color in [(1024,(.08,.88),"1 MiB",blue),
                                    (default_kib,(.42,.93),f"默认 {default_kib/1024:g} MiB",green),
                                    (4096,(.77,.94),"4 MiB",blue)]:
        if kib in by_capacity:
            rate=100*by_capacity[kib]["l2_read_hit_rate"]
            ax.scatter([kib/1024],[rate],color=color,s=50,zorder=4)
            ax.annotate(f"{label}：{rate:.2f}%",(kib/1024,rate),xytext=position,textcoords="axes fraction",
                        fontsize=10,color=color,arrowprops=dict(arrowstyle="-",color=color,lw=.8))
    small=[r for r in valid if r["l2_kib"]<=128]
    if small:
        inset=ax.inset_axes([.58,.13,.36,.38])
        inset.plot([r["l2_kib"] for r in small],[r["l2_read_hit_rate"]*100 for r in small],color=blue,lw=1.8,marker="o",ms=4)
        inset.set(xlim=(0,136),ylim=(0,max(r["l2_read_hit_rate"] for r in small)*115),xticks=[16,64,128],
                  xlabel="每 CE 容量（KiB）",ylabel="命中率（%）")
        inset.set_title("小容量放大：16–128 KiB",fontsize=11,pad=8)
        inset.tick_params(labelsize=9,colors=gray)
        inset.xaxis.label.set_size(9);inset.yaxis.label.set_size(9)
        inset.grid(color="#e7edf2",lw=.6)
    fig.text(.095,.075,f"{len(valid)} 个有 L2 的完整仿真点；连线仅辅助阅读，未做平滑。",fontsize=10,color=gray)
    fig.text(.095,.035,"0 MiB 表示旁路 L2，命中率不适用，因此不画成 0% 数据点。",fontsize=10,color=gray)
    for extension in ("png","svg"):
        fig.savefig(output.with_suffix("."+extension),dpi=180,facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="output basename for PNG and SVG")
    parser.add_argument("--reference-json", type=Path, help="optional external simulation reference, not a capacity sweep")
    args = parser.parse_args()
    summary = json.loads(args.summary.read_text(encoding="utf-8"))
    profile = dict(line.split("#", 1)[0].strip().split("=", 1)
                   for line in args.summary.with_name("base.cfg").read_text(encoding="utf-8").splitlines()
                   if "=" in line.split("#", 1)[0])
    device = summary.get("device_name", profile["name"]).split(" (", 1)[0]
    rows = sorted(summary["records"], key=lambda row: row["l2_kib"])
    points = {row["l2_kib"]: row["microseconds"] for row in rows}
    reference = json.loads(args.reference_json.read_text(encoding="utf-8")) if args.reference_json else None
    if reference and reference["shape"] != summary["shape"]:
        raise ValueError("reference GEMM shape does not match the sweep")
    times = list(points.values()) + ([reference["microseconds"]] if reference else [])
    span = max(times) - min(times)
    tick = 20 if span >= 80 else 10 if span >= 40 else 5 if span >= 20 else 1
    ymin = math.floor((min(times) - .05 * span) / tick) * tick
    ymax = math.ceil((max(times) + .05 * span) / tick) * tick
    font = Path("C:/Windows/Fonts/msyh.ttc")
    if font.exists():
        font_manager.fontManager.addfont(str(font))
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=str(font)).get_name()
    else:
        plt.rcParams["font.family"] = ["Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams.update({"axes.unicode_minus": False, "font.size": 12, "svg.fonttype": "path"})
    blue, green, gray = "#2368a2", "#198463", "#566779"
    fig, ax = plt.subplots(figsize=(12, 6.8), facecolor="white")
    fig.subplots_adjust(left=.095, right=.96, top=.81, bottom=.18)
    fig.text(.095, .935, f"{device}：L2 容量对 GEMM 耗时的影响", fontsize=21, weight="bold", color="#203040")
    shape = " × ".join(map(str, summary["shape"]))
    tile = " × ".join(map(str, summary["tile"]))
    fig.text(.095, .875, f"{shape} GEMM  ·  FP16 输入 / FP32 输出  ·  {tile} 分块  ·  无 split-K", color=gray, fontsize=11)
    cus = int(profile["cu_count"])
    peak = float(profile["tile_peak.cube.float16.float32"].split()[0]) * cus * float(profile["core_frequency_mhz"]) / 1e6
    hbm = float(profile["dram_bandwidth_gbps"]) / 1000
    tsm = float(profile["shared_bytes_per_cycle"])
    fig.text(.095, .835, f"FP16 Cube：{peak:g} TFLOPS  ·  HBM：{hbm:g} TB/s  ·  {cus} CU  ·  TSM：读写共享 {tsm:g} B/cycle/CU（参考假设）", color=gray, fontsize=9.5)
    ax.plot([r["l2_kib"] / 1024 for r in rows], [r["microseconds"] for r in rows],
            color=blue, lw=2.5, marker="o", ms=5, zorder=3)
    if reference:
        value = reference["microseconds"]
        ax.axhline(value, color="#b45a38", linestyle="--", linewidth=1.8, zorder=2)
        ax.text(.03, value + .025*span, f"{reference['label']}：{value:.2f} µs",
                transform=ax.get_yaxis_transform(), color="#b45a38", fontsize=11)
    ax.set(xlim=(-.04, 4.08), ylim=(ymin, ymax), xlabel="每 CE 的 L2 容量（MiB，线性刻度）", ylabel="GEMM 预测耗时（µs，越低越好）")
    ax.set_xticks([0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4])
    ax.set_yticks(range(ymin, ymax + 1, tick))
    ax.grid(axis="y", color="#dfe6ec", lw=.8)
    ax.spines[["top", "right"]].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#a5b2bf")
    ax.tick_params(colors=gray)
    for capacity, xytext, label in [
        (0, (.05, .59) if reference else (.05, .94), "无 L2"),
        (256, (.15, .40) if reference else (.15, .72), "256 KiB"),
        (4096, (.76, .20), "4 MiB"),
    ]:
        if capacity in points:
            ax.annotate(f"{label}：{points[capacity]:.3f} µs", (capacity/1024, points[capacity]),
                        xytext=xytext, textcoords="axes fraction", fontsize=10, color=blue,
                        arrowprops=dict(arrowstyle="-", color=blue, lw=.8))
    default_kib = int(profile["local_cache_bytes"]) // 1024
    if default_kib in points:
        default_mib = default_kib / 1024
        ax.axvline(default_mib, color=green, ls="--", lw=1, alpha=.5)
        ax.scatter([default_mib], [points[default_kib]], s=65, color=green, zorder=4)
        ax.annotate(f"默认 {default_mib:g} MiB\n{points[default_kib]:.3f} µs", (default_mib, points[default_kib]),
                    xytext=(.41, .32), textcoords="axes fraction", fontsize=11, color=green,
                    arrowprops=dict(arrowstyle="-", color=green, lw=.9))
    small = [r for r in rows if r["l2_kib"] <= 64]
    if small:
        inset = ax.inset_axes([.60, .43, .36, .32] if reference else [.60, .52, .36, .39])
        inset.plot([r["l2_kib"] for r in small], [r["microseconds"] for r in small],
                   color=blue, lw=1.8, marker="o", ms=4)
        small_times = [r["microseconds"] for r in small]
        padding = max((max(small_times)-min(small_times))*.15, .1)
        inset.set(xlim=(-2, 66), ylim=(min(small_times)-padding, max(small_times)+padding), xticks=[0, 16, 32, 48, 64])
        inset.yaxis.set_major_locator(MaxNLocator(3))
        inset.set_title("小容量放大：0–64 KiB", fontsize=11, pad=8)
        inset.set_xlabel("每 CE 容量（KiB）", fontsize=9, labelpad=3)
        inset.set_ylabel("耗时（µs）", fontsize=9)
        inset.tick_params(labelsize=9, colors=gray)
        inset.grid(color="#e7edf2", lw=.6)
        for spine in inset.spines.values():
            spine.set_color("#b4c1cd")
    foot = "A5 为用户提供的 TileSim 仿真参考值，虚线不代表 A5 的 L2 容量扫描。" if reference else f"主图纵轴从 {ymin:g} µs 起。"
    fig.text(.095, .075, f"{len(rows)} 个完整仿真点；连线未做平滑。{foot}", fontsize=9, color=gray)
    fig.text(.095, .035, "AIU 写入与 Cube 取数共用 TSM 预算尚未校准；0 表示无 L2，CE/NoC 约束保持不变。", fontsize=10, color=gray)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for extension in ("png", "svg"):
        fig.savefig(args.output.with_suffix("." + extension), dpi=180, facecolor="white")
    plt.close(fig)
    plot_hit_rate(summary,profile,rows,args.output.with_name(args.output.name+"-hit-rate"))
    plot_mfu(summary,profile,args.output.with_name(args.output.name+'-mfu'))
    print(json.dumps({"points": len(rows), "output": str(args.output)}))


if __name__ == "__main__":
    main()
