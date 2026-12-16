"""Apply compiler-verified, full-register accumulator overwrites to a tile DAG."""
from collections import Counter
import hashlib
import re


def apply_accumulator_overwrites(doc, evidence, pasm):
    """Evidence associates a semantic GEMM origin with its audited machine-code range."""
    if "phases" not in doc or "region_origins" not in doc.get("analysis", {}):
        raise ValueError("accumulator proof requires a compiled dual-stage tile DAG")
    if (doc["analysis"]["bundle_sha256"] != evidence["bundle_sha256"] or
            hashlib.sha256(pasm).hexdigest() != evidence["pasm_sha256"]):
        raise ValueError("accumulator evidence does not match bundle/PASM")
    if len(doc["phases"]) != 1 or doc["lanes"] != 1 or doc["phases"][0]["iterations"] != 1:
        raise ValueError("accumulator proof requires an expanded single-lane tile DAG")
    phase = doc["phases"][0]
    origins = doc["analysis"]["region_origins"]
    templates = {t["id"]: t for t in doc["templates"]}
    matrix = re.compile(r"^[ \t]*([0-9a-f]+):[ \t]*(?:[0-9a-f]{2}[ \t]+)+v\.(mm|mma)\.f32\.f16\.m16n16k16\s+([^\n]+)", re.M)
    instructions = [(int(pc, 16), op, args.strip()) for pc, op, args in matrix.findall(pasm.decode())]
    branches = [int(pc, 16) for pc in re.findall(
        r"^[ \t]*([0-9a-f]+):[^\n]*?\bs\.(?:jmp|bra|cbranch|call|ret)[\w.]*\b", pasm.decode(), re.M
    )]
    sizes = {}
    for origin, bounds in evidence["ranges"].items():
        lo, hi = [int(pc,16) for pc in bounds]
        group = [(pc,op,args) for pc,op,args in instructions if lo <= pc <= hi]
        schedule = doc["analysis"]["implementation"]["operations"][origin]["matrix_pipeline"]
        if (not group or not schedule or any(lo <= pc <= hi for pc in branches) or
                len(group) != schedule["mma_per_warp"] or
                group[0][0] != lo or group[-1][0] != hi):
            raise ValueError(f"{origin}: machine range and lowered matrix work disagree")
        initialized = set()
        for _, op, args in group:
            operands = [a.strip() for a in args.split(",")]
            dest = re.fullmatch(r"vreg\[(\d+):(\d+)\]", operands[0])
            if not dest or len(operands) != (3 if op == "mm" else 4):
                raise ValueError(f"{origin}: unsupported matrix instruction")
            first, last = map(int,dest.groups())
            regs = set(range(first,last+1))
            if last-first != 7 or (op == "mm" and initialized & regs):
                raise ValueError(f"{origin}: ambiguous destination fragments")
            if op == "mma" and (operands[-1]!=operands[0] or not regs <= initialized):
                raise ValueError(f"{origin}: accumulator is read before being defined")
            initialized.update(regs)
        sizes[origin] = len(initialized) * 32 * schedule["warps"]
    # Require an exact full-view fill, followed by an ordered overwriting GEMM.
    # Any intervening use of the allocation (including aliases) disqualifies it.
    by_id = {}
    pending = {}
    uses = Counter(r["template"] for r in phase["regions"])
    removed = []
    for r in phase["regions"]:
        rid = r["id"]
        by_id[rid] = r
        t = templates[r["template"]]
        origin = origins[rid]
        if origin in sizes and t.get("steady_operations") and len(r["writes"]) == 1:
            view, = r["writes"]
            allocation = doc["views"][view]["allocation"]
            fill = pending.get(allocation)
            if fill and fill["writes"] == [view]:
                ft = templates[fill["template"]]
                op, = ft["operations"]
                todo = [e["region"] for e in r["depends"] if e["distance"]==0]
                seen = set()
                while todo and fill["id"] not in seen:
                    node = todo.pop()
                    if node in seen:
                        continue
                    seen.add(node)
                    todo.extend(e["region"] for e in by_id[node]["depends"] if e["distance"]==0)
                if fill["id"] in seen and op["elements"] == sizes[origin] and uses[ft["id"]]==1:
                    ft["operations"] = [dict(id=op["id"],kind="delay",cycles=0,
                                             source="accumulator overwritten by PASM v.mm")]
                    removed.append([fill["id"],rid,origin])
        for v in r["reads"] + r["writes"]:
            pending.pop(doc["views"][v]["allocation"],None)
        ops = t["operations"]
        if (len(ops)==1 and ops[0].get("op") in ("fill","clear") and
                ops[0].get("dtype")=="float32" and not r["reads"] and len(r["writes"])==1
                and t["execution"]=="dag" and t["chunks"]==1):
            v = doc["views"][r["writes"][0]]
            if (doc["allocations"][v["allocation"]]["storage"]=="register" and
                    sum(b-a for a,b in v["ranges"])==4*ops[0]["elements"]):
                pending[v["allocation"]] = r
    doc["analysis"]["accumulator_overwrites"] = dict(evidence=evidence, eliminated=removed)
    return removed
