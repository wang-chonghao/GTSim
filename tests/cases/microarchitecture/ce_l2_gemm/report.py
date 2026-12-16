"""Merge independently run capacities; preserve original reports and draw offline results."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import shutil
from metrics import gemm_mfu


def engine_map(summary):
    normalized={k.replace("\\","/"):v for k,v in summary["source_sha256"].items()}
    return {k:v for k,v in normalized.items() if k.startswith(("scripts/","src/"))}


def engine_id(mapping):
    return hashlib.sha256(json.dumps(mapping,sort_keys=True).encode()).hexdigest()


def validate_engines(path,engines,signature):
    """An explicit full-case replay is required before combining model revisions."""
    evidence=json.loads(path.read_text())
    if evidence["schema"]!="gtsim.engine-control.v1": raise ValueError("unknown engine control schema")
    if (evidence["input_sha256"],evidence["base_profile_sha256"],tuple(evidence["placement"])) != signature:
        raise ValueError("engine control does not match this experiment")
    if engines != evidence["engines"]: raise ValueError("engine control does not cover all engine revisions")
    reports=[]
    for item in evidence["reports"]:
        raw=(path.parent/item["file"]).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=item["sha256"]: raise ValueError("engine control report hash mismatch")
        reports.append(json.loads(raw))
    if len(reports)!=2: raise ValueError("engine control requires reference and replay reports")
    for key in ("cycles","compute_cycles","drain_cycles","memory_stats","physical_service_cycles","accounting","events"):
        if reports[0][key]!=reports[1][key]: raise ValueError(f"engine control differs: {key}")
    if reports[0]["experiment"]["l2_kib"]!=reports[1]["experiment"]["l2_kib"]:
        raise ValueError("engine control capacities differ")
    return evidence


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs",type=Path,nargs="+")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--html",type=Path,required=True)
    parser.add_argument("--chart-svg",type=Path,help="inline the capacity plot SVG for an offline report")
    parser.add_argument("--hit-chart-svg",type=Path,help="inline the effective-byte L2 read hit-rate plot")
    parser.add_argument("--mfu-chart-svg",type=Path,help="inline useful-work MFU plot")
    parser.add_argument("--render-only",action="store_true",help="render one existing output directory without copying or rewriting raw summary")
    parser.add_argument("--engine-control",type=Path,help="explicit full-case replay evidence for mixed engine revisions")
    args=parser.parse_args()
    if args.render_only and (len(args.inputs)!=1 or args.inputs[0].resolve()!=args.output.resolve()):
        raise ValueError('render-only requires the existing input and output directory to match')
    sources=[(p,json.loads((p/"summary.json").read_text())) for p in args.inputs]
    signatures={(s["input_sha256"],s["base_profile_sha256"],
                 tuple(json.loads((p/"placement.json").read_text()))) for p,s in sources}
    if len(signatures)!=1: raise ValueError("cannot merge different DSLs, profiles or CTA placements")
    engines={}
    for _,s in sources:
        engines.update(s.get("engines",{engine_id(engine_map(s)):engine_map(s)}))
    validation=None
    if len(engines)>1:
        if not args.engine_control: raise ValueError("different engines require explicit --engine-control evidence")
        validation=validate_engines(args.engine_control,engines,next(iter(signatures)))
    args.output.mkdir(parents=True,exist_ok=True)
    base=sources[0][1]
    records={}
    for directory,summary in sources:
        for record in summary["records"]:
            record=dict(record)
            record.setdefault("engine_id",engine_id(engine_map(summary)))
            kib=record["l2_kib"]
            if kib in records: raise ValueError(f"duplicate capacity {kib}; choose one result explicitly")
            records[kib]=record
            for suffix in ("cfg","report.json"):
                if not args.render_only:
                    shutil.copy2(directory/f"l2_{kib}KiB.{suffix}",args.output)
    if not records: raise ValueError("no completed records")
    for name in ("gemm.region.json","placement.json","base.cfg"):
        if not args.render_only:
            shutil.copy2(sources[0][0]/name,args.output)
    base["records"]=[records[k] for k in sorted(records)]
    base["engines"]=engines
    base["engine_control"]=validation
    base["run_provenance"]=[dict(directory=str(p),source_sha256=s["source_sha256"]) for p,s in sources]
    if not args.render_only:
        (args.output/"summary.json").write_text(json.dumps(base,indent=2)+"\n")
    rows=base["records"]
    shape="×".join(map(str,base["shape"]))
    tile="×".join(map(str,base["tile"]))
    ctas=base["accounting"]["ctas"]
    layout=base.get("layout","row-major")
    profile=dict(line.split("=",1) for line in (args.output/"base.cfg").read_text().splitlines()
                 if "=" in line and not line.lstrip().startswith("#"))
    device=base.get("device_name",profile.get("name","PPU")).split(" (",1)[0]
    mfu_data=gemm_mfu(base,profile)
    (args.output/'mfu.json').write_text(json.dumps(mfu_data,indent=2)+'\n')
    mfu_rows={r['l2_kib']:r for r in mfu_data['records']}
    mfu_explanation=(f"MFU = 2×M×N×K ÷（完整 kernel 秒数 × 全卡 FP16 Cube 峰值）。"
                     f"本例有效计算量 {mfu_data['useful_flops']:,} FLOP，峰值 {mfu_data['peak_tflops']:.4f} TFLOPS；"
                     "计时包含最终写回。由于没有分型 padding，Cube 服务按峰值计量，本例 MFU 与 Cube 平均忙率数值相同；两者不是两个独立的性能证据。")
    cus=int(profile["cu_count"])
    group=int(profile["cus_per_local_cache"])
    ces=(cus+group-1)//group
    pipelined=base.get("operand_pipeline",False)
    stages=base.get("stages",2)
    register_stages=base.get("register_stages",stages)
    schedule=(f"{stages} 级 TSM 缓冲、{register_stages} 级寄存器操作数缓冲；下一 K 块取数与当前 Cube 可重叠"
              if pipelined else f"{stages} 级 TSM 缓冲；TSM 读取与同块 Cube 保留串行边界")
    budget=base["accounting"]["register_budget"]["requested_bytes"]/1024
    dsl=json.loads((args.output/"gemm.region.json").read_text())
    tsm_kib=dsl["cta"]["tsm_bytes"]/1024
    residency=base["accounting"]["resident_ctas_per_cu"]
    default_kib=int(profile["local_cache_bytes"])//1024
    overview=""
    if 0 in records and default_kib in records:
        without,default=records[0],records[default_kib]
        reduction=1-default["microseconds"]/without["microseconds"]
        overview=(f"无 L2：{without['microseconds']:.3f} µs；默认 {default_kib/1024:g} MiB/CE："
                  f"{default['microseconds']:.3f} µs，耗时变化 {-reduction:+.2%}。"
                  f"对应 Cube 平均忙率为 {without['cube_utilization']:.2%} → {default['cube_utilization']:.2%}。")
    headings=["每 CE L2","预测耗时 / µs","有效算力 / TFLOPS","MFU","Cube 平均忙率","L2 读命中率","LLC 读 / MiB","HBM 读 / MiB"]
    cells=[[("0（无 L2）" if r["l2_kib"]==0 else f'{r["l2_kib"]} KiB' if r["l2_kib"]<1024 else f'{r["l2_kib"]/1024:g} MiB'),
            f'{r["microseconds"]:.3f}',f'{mfu_rows[r["l2_kib"]]["achieved_tflops"]:.2f}',f'{mfu_rows[r["l2_kib"]]["mfu"]:.2%}',f'{r["cube_utilization"]:.2%}',
            "—" if r["l2_read_hit_rate"] is None else f'{r["l2_read_hit_rate"]:.2%}',
            f'{r["llc_read_bytes"]/2**20:.2f}',f'{r["hbm_read_bytes"]/2**20:.2f}'] for r in rows]
    md=f"# {device} 普通 GEMM：CE L2 容量扫描结果\n\n{shape}，FP16 输入、FP32 累加/输出；{tile} 分块，{layout}，固定 CTA 映射，无 split-K。\n\n"
    md+=f"{schedule}。每 CTA 寄存器 {budget:g} KiB、TSM {tsm_kib:g} KiB；每 CU 驻留 {residency} CTA。所有容量点使用同一 DSL 和映射。\n\n"
    md+="|"+"|".join(headings)+"|\n|"+"|".join(["---"]*len(headings))+"|\n"
    md+="\n".join("|"+"|".join(row)+"|" for row in cells)+"\n"
    if overview:md+="\n"+overview+"\n"
    md+='\n'+mfu_explanation+'\n'
    (args.output/"RESULTS.md").write_text(md,encoding="utf-8")
    table="<tr>"+"".join(f"<th>{html.escape(c)}</th>" for c in headings)+"</tr>"
    table+="".join("<tr>"+"".join(f"<td>{html.escape(c)}</td>" for c in row)+"</tr>" for row in cells)
    chart=""
    for chart_path in (args.chart_svg,args.mfu_chart_svg,args.hit_chart_svg):
        if chart_path:
            svg=chart_path.read_text(encoding="utf-8")
            chart+="<section>"+svg[svg.index("<svg"):]+"</section>"
    document=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{html.escape(device)} · CE L2 容量实验</title>
<style>body{{font:16px system-ui,sans-serif;color:#203040;background:#f5f7fa;max-width:1120px;margin:40px auto;padding:0 24px}}section{{background:white;padding:24px;border-radius:12px;margin:20px 0}}h1{{font-size:26px}}p{{line-height:1.7}}table{{width:100%;border-collapse:collapse}}td,th{{padding:12px;text-align:right;border-bottom:1px solid #dce2e8}}td:first-child,th:first-child{{text-align:left}}th{{background:#edf3f8}}img,section>svg{{width:100%;height:auto}}small{{color:#596979}}</style>
<h1>{html.escape(device)} · CE 级 L2 容量对照</h1>
<p>普通 {shape} GEMM · FP16 输入 / FP32 累加与输出 · 无 split-K、atomic 或量化</p>
<section><b>只改变每 CE 的 L2 容量</b><p>固定 {cus} CU / {ces} CE、{tile} 分块、{ctas} CTA、{layout} 布局；{schedule}。每 CTA 寄存器 {budget:g} KiB、TSM {tsm_kib:g} KiB，每 CU 驻留 {residency} CTA。映射：{html.escape(base['placement'])}。各组从冷缓存开始，其他容量、带宽与延迟保持不变。</p></section>
{chart}
<section><b>保留当前 TSM 带宽设置</b><p>AIU 写入 TSM 与操作数读取仍共用 {html.escape(profile['shared_bytes_per_cycle'])} B/cycle/CU 的预算，没有删除读取服务或搬运时延。{schedule}；每次 Cube 仍等待自己的操作数与前一轮累加完成。这个共享端口范围是当前模型假设，尚非 PPU 实卡定标；本图比较固定假设下的 L2 容量作用。</p></section>
<section><table>{table}</table><p>{overview}</p><p>{mfu_explanation}</p></section>
<section><b>如何解读</b><p>L2 命中率按有效读字节计算。Cube 平均忙率 = 各 CU 的 Cube 忙碌时长之和 ÷ {cus} ÷ kernel 总时长。本例 Cube 作业只消耗 Cube 资源、执行时按峰值服务，因此代码用累计 Cube 纯服务周期 ÷（{cus} × 整体周期）计算；又因没有分型 padding，也等于 GEMM 总 FLOP ÷（全卡 Cube 峰值 FLOP/s × 整体秒数）。这里不包括指令在途或等待时间，不能直接对应实卡 ACU active/busy 指标。先看 LLC 流量是否下降，再看总耗时；两者不必同比改善。</p>
<p>正容量时输入经过 L2→TSM，不经过 KVD；输出经过 KVD。0 表示旁路 L2 的查询、填充、SRAM 读写服务及增量延迟，保留 CE 的 NoC 返回上限与 LLC 全片带宽。无 L2 时命中率不适用。</p>
<p>模型不合并并发同地址 miss。最终耗时包含脏数据回写；更改容量也会改变完成顺序和后续缓存复用，因此曲线不强制单调。这里没有比较真实芯片面积或 SRAM 容量增大后的物理延迟变化。{'本表合并两个引擎版本；新增旁路逻辑后，1.5 MiB 完整对照的时间、工作量、缓存统计和服务量完全一致，验证证据随结果归档。' if validation else ''}</p>
<small>DSL SHA-256：{base['input_sha256']}<br>源码版本：{base['source_commit']}，另附实际模型源码 hash（含未提交改动）。原始报告见同仓实验目录。</small></section></html>'''
    args.html.parent.mkdir(parents=True,exist_ok=True)
    args.html.write_text(document,encoding="utf-8")
    print(json.dumps(dict(report=str(args.html),capacities_kib=sorted(records))))


if __name__=="__main__": main()
