"""Read-only Markdown views of a validated Tile program. No scheduling changes."""

from collections import Counter, defaultdict
from itertools import groupby
import re


def compact_ids(values):
    """Compress only exact contiguous, non-padded numeric runs."""
    names = list(dict.fromkeys(values))
    output = []
    i = 0
    while i < len(names):
        first = names[i]
        match = re.fullmatch(r"(.*?)([1-9][0-9]*|0)", first)
        j = i + 1
        if match and not match[1][-1:].isdigit():
            while j < len(names) and names[j] == match[1] + str(int(match[2]) + j - i):
                j += 1
        output.append(first if j == i + 1 else first + "…" + names[j - 1])
        i = j
    return ", ".join(output) or "—"


def cell(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace("|", "&#124;").replace("\n", " ")


def byte_size(n):
    for size, unit in ((1048576, "MiB"), (1024, "KiB")):
        if n and not n % size:
            return f"{n // size} {unit}"
    return f"{n:,} B"


def describe_op(op):
    kind = op["kind"]
    if kind == "vector_issue":
        return f"PASM SIMD +{op['lane_ops']:,} lane ops (proxy)"
    if kind == "vector":
        dtype = op["dtype"]
        if op.get("output_dtype", dtype) != dtype:
            dtype += "→" + op["output_dtype"]
        replicas = op.get("replicas", 1)
        copies = f" × {replicas} 副本" if replicas != 1 else ""
        return f"{op['op']} {dtype} [{op['elements']:,}]{copies}"
    if kind == "cube":
        shape = "×".join(map(str, op["mnk"]))
        fragments = f" × {op['fragments']} fragments" if "fragments" in op else ""
        return f"Cube {op['dtype']}→{op.get('output_dtype', 'float32')} [{shape}]{fragments}"
    if kind == "memory":
        requested = sum(hi - lo for lo, hi in op["ranges"]) * op.get("repeat", 1)
        return f"{op['access']} {op['allocation']} / {op['path']} {byte_size(requested)}"
    if kind == "copy_command":
        return f"copy_command × {op['commands']}"
    if kind == "port":
        return f"{op['port']} {byte_size(op['bytes'])}"
    source = op.get("source", kind)
    return {
        "semantic ordering only": "顺序约束",
        "AllReduce shared-stage pre-store barrier": "归约写前同步",
        "AllReduce shared-stage post-store barrier": "归约写后同步",
    }.get(source, "等待 " + source)


def operations(template):
    parts = []
    for key, stage in (("operations", ""), ("steady_operations", "稳态 "), ("drain_operations", "收尾 ")):
        ops = template.get(key, [])
        if not ops:
            continue
        chain = (len(ops) <= 6 and all(op.get("depends", []) == [prev["id"]]
                                     for prev, op in zip(ops, ops[1:])))
        if chain:
            parts.append(stage + " → ".join(map(describe_op, ops)))
        else:
            counts = Counter(map(describe_op, ops))
            parts.append(stage + " · ".join(f"{op} × {n}" if n > 1 else op for op, n in counts.items()))
    return " / ".join(parts)


def dependencies(regions):
    def natural(name):
        return [int(p) if p.isdecimal() else p for p in re.split(r"([0-9]+)", name)]

    groups = defaultdict(list)
    members = {region["id"] for region in regions} if len(regions) > 1 else set()
    for region in regions:
        for edge in region["depends"]:
            internal = edge["region"] in members and edge["distance"] == 0
            key = internal, edge["distance"], edge["event"], edge["lanes"]
            groups[key].append(edge["region"])
    result = []
    for (internal, distance, event, lanes), parents in sorted(groups.items()):
        suffix = f" [i−{distance}]" if distance else ""
        if event != "complete":
            suffix += " " + event
        if lanes != "same":
            suffix += " " + lanes
        result.append(("组内 " if internal else "") + compact_ids(sorted(set(parents), key=natural)) + suffix)
    return " · ".join(result) or "—"


def render(program):
    launch = program.document
    family = launch["schema"] == "gtsim.region.family.v1"
    doc = program.program_for(0).document if family else launch
    cta = doc["cta"]
    analysis = doc.get("analysis", {})
    origins = analysis.get("region_origins", {})
    templates = {t["id"]: t for t in doc["templates"]}
    copy = analysis.get("copy_calibration", {})
    output = [
        "# Tile DSL 结构概览",
        "",
        f"**{cell(copy.get('kernel') or launch.get('kernel') or 'Tile')}** · {program.profile.model}",
        "",
        f"Grid {' × '.join(map(str, launch['grid']))}，共 {program.ctas:,} 个 CTA。"
        f"每个示例 CTA 有 {cta['warps']} 个 warp，TSM {byte_size(cta['tsm_bytes'])}，"
        f"寄存器预算 {byte_size(cta['register_bytes'])}。",
        "",
        "只展示 CTA 0 所属的特化版本。其他 CTA 的控制流和地址可能不同。" if family
        else "按单个 CTA 的模板展示，循环和分块保留原有次数。",
        "",
        "箭头表示直接依赖，间隔点仅列出工作量。连续同类区域合并展示，前驱列取并集。"
        "操作量按每次模板列出。Cube 的 M×N×K 是 DSL 计费形状，可能已合并多个分块。"
        "访存字节为请求量，实际缓存填充和 HBM 流量见仿真报告。",
    ]
    if copy:
        output += ["", f"搬运校验为 {cell(copy.get('mode', 'standard'))} / {cell(copy.get('status', 'unknown'))}。"]
    missing = analysis.get("sdk_uncovered_transfers")
    if missing:
        output.append("未覆盖的搬运有 " + cell(compact_ids(missing)) + "。")
    if analysis.get("sdk_refinements"):
        output.append("SDK 补充了 " + cell("、".join(
            f"{origin} ({spec['kind']})" for origin, spec in analysis["sdk_refinements"].items())) + "。")

    def storage(views):
        labels = {"tsm": "TSM", "register": "Reg", "global": "GM"}
        names = sorted({doc["views"][view]["allocation"] for view in views})
        return ", ".join(f"{labels.get(doc['allocations'][name]['storage'], '其他')} {name}"
                         for name in names) or "—"

    def signature(region):
        template = templates[region["template"]]
        mode = template["execution"]
        route = template.get("copy", {}).get("kind")
        if route:
            mode += " / " + route.upper()
        if template["chunks"] > 1:
            mode += f" × {template['chunks']}" if mode == "stream" else f" ({template['chunks']} 块已展开)"
        origin = origins.get(region["id"], region["template"])
        return origin, mode, storage(region["reads"]), storage(region["writes"]), operations(template)

    for phase in doc["phases"]:
        regions = phase["regions"]
        output.extend([
            "", f"## {cell(phase['id'])} · 迭代 {phase['iterations']} 次 · 窗口 {phase['window']} · {len(regions)} 个区域",
            "", "| 区域 | 来源 | 执行方式 | 读入 | 操作 | 写出 | 前驱 |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ])
        for (origin, mode, reads, writes, work), group in groupby(regions, signature):
            members = list(group)
            name = compact_ids(r["id"] for r in members)
            if len(members) > 1:
                name += f"（{len(members)} 个）"
            row = (name, origin, mode, reads, work, writes, dependencies(members))
            output.append("| " + " | ".join(map(cell, row)) + " |")
    output.extend(["", "每条依赖的精确范围、初始条件和编译器证据保留在原始 JSON 中。", ""])
    return "\n".join(output)
