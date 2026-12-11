"""Compiler-derived matrix traffic and bounded fill/steady/drain roofline regions.

This is a resource model, not a PASM scheduler. Local fragment definitions and
MMA uses establish the first packet and final consumers; all intervening work
is conserved and competes for the same physical resources as other regions.
"""
from math import prod

from gtsim_region_model import require
from gtsim_tilelang import ELEMENT_BITS, MMA


def matrix_schedule(ir, root, threads):
    """Count dynamic inner-loop work once per origin (not once per clone).

    No predicates, unknown loop bounds, conversions, or register-input GEMMs
    are silently interpreted as a shared-memory operand pipeline.
    """
    loads, matrices, definitions, accumulators = [], [], {}, {}

    def access(ref, env):
        name, args = ir.call(ref)
        require(name == "tirx.tvm_access_ptr", "matrix fragment requires an access pointer")
        dtype = ir.data(args[0])["dtype"]
        return args[1], ir.scalar(args[2], env), ir.scalar(args[3], env), dtype

    def walk(ref, env):
        kind, data = ir.kind(ref), ir.data(ref)
        if kind == "tirx.For":
            lo, count = ir.scalar(data["min"], env), ir.scalar(data["extent"], env)
            require(not data.get("thread_binding") and 0 < count <= 1024, "unsupported matrix loop")
            for i in range(lo, lo + count):
                walk(data["body"], {**env, data["loop_var"]: i})
        elif kind == "tirx.Evaluate":
            value = data["value"]
            if ir.kind(value) != "tirx.Call":
                require(ir.kind(value) == "ir.IntImm", "unsupported matrix evaluation")
                return
            name, args = ir.call(value)
            if name == "tirx.tvm_storage_sync":
                # An entry shared-memory fence precedes all fragment work.
                # Region input dependencies retain producer completion; basic
                # mode excludes the instruction's own synchronization cost.
                # An interior fence cannot be erased by resource pooling.
                require(not loads and not matrices and len(args) == 1
                        and ir.scalar(args[0], env) in ("shared", "shared.dyn"),
                        "matrix pipeline contains an interior/unsupported storage fence")
                return
            if name in ("tl.tix_ldmatrix_swzl", "tl.ptx_ldmatrix"):
                require(ir.scalar(args[1], env) == 4, "matrix pipeline only supports audited x4 loads")
                require(ir.scalar(args[0], env) in (0, 1), "unsupported matrix transpose")
                if name == "tl.tix_ldmatrix_swzl":
                    require(len(args) == 6 and all(ir.scalar(a, env) in (0, 1) for a in args[4:]),
                            "unsupported matrix swizzle mode")
                else:
                    require(len(args) == 4 and ir.scalar(args[0], env) == 0,
                            "unsupported plain matrix load")
                # Shared address expressions include outer tile/CTA variables;
                # byte domains are checked by the semantic frontend. Only the
                # local destination offset is needed for producer/use analysis.
                op, source = ir.call(args[2])
                require(op == "tirx.tvm_access_ptr" and ir.scope(source[1]).startswith("shared"),
                        "matrix source must be shared memory")
                ptr, offset, extent, dtype = access(args[3], env)
                require(ir.scope(ptr) == "local" and ELEMENT_BITS[dtype] in (8, 16, 32),
                        "unsupported matrix destination")
                count = 128 // ELEMENT_BITS[dtype]  # four words per participating thread
                require(extent >= count, "matrix destination extent too small")
                index = len(loads)
                loads.append(dict(bytes=16 * threads, consumers=[]))
                for slot in range(offset, offset + count):
                    definitions[ptr, slot] = index
            elif name == "tirx.ptx_mma":
                shape, row, col, typ, typ_b, acc = [ir.scalar(a, env) for a in args[:6]]
                require((shape, typ) in MMA and typ == typ_b and (row, col, acc) == ("row", "col", "fp32"),
                        "unsupported matrix encoding")
                _, dtype, mnk = MMA[shape, typ]
                m, n, k = mnk
                producers = set()
                for p, offset, count in ((args[6], args[7], m * k // 32),
                                          (args[8], args[9], k * n // 32)):
                    base = ir.scalar(offset, env)
                    for slot in range(base, base + count):
                        require((p, slot) in definitions, "MMA operand lacks a fragment producer")
                        producers.add(definitions[p, slot])
                index = len(matrices)
                base = ir.scalar(args[11], env)
                output = [(args[10], i) for i in range(base, base + m*n//32)]
                previous = sorted({accumulators[key] for key in output if key in accumulators})
                matrices.append(dict(dtype=dtype, mnk=list(mnk), producers=sorted(producers), previous=previous))
                for key in output:
                    accumulators[key] = index
                for producer in producers:
                    loads[producer]["consumers"].append(index)
            else:
                raise ValueError(f"matrix pipeline contains unsupported instruction {name}")
            require(len(loads) + len(matrices) <= 16384, "matrix inner schedule exceeds bound")
        elif kind in ("tirx.SeqStmt", "tirx.AttrStmt", "tirx.AllocBuffer"):
            for child in ir.children(ref):
                walk(child, env)
        else:
            raise ValueError(f"matrix pipeline contains unsupported statement {kind}")

    require(threads > 0 and threads % 32 == 0, "matrix pipeline requires whole warps")
    walk(root, {})
    require(loads and matrices and all(x["consumers"] for x in loads), "unused/missing matrix fragment")
    require(all((x["dtype"], x["mnk"]) == (matrices[0]["dtype"], matrices[0]["mnk"]) for x in matrices),
            "mixed matrix instructions require separate regions")
    first = matrices[0]["producers"]
    # All consumers of the final load must finish after its arrival. This is a
    # nonzero resource drain, not a free latency-only completion marker.
    last = set(loads[-1]["consumers"])
    for index, item in enumerate(matrices):
        if last.intersection(item["previous"]):
            last.add(index)
    require(len(matrices) - 1 in last, "final load is not in the final matrix wave")
    return dict(dtype=matrices[0]["dtype"], mnk=matrices[0]["mnk"], warps=threads // 32,
                loads_per_warp=len(loads), mma_per_warp=len(matrices),
                read_bytes=sum(x["bytes"] for x in loads),
                first_read_bytes=sum(loads[i]["bytes"] for i in first),
                drain_mma_per_warp=len(last),
                useful_flops=sum(2 * prod(x["mnk"]) for x in matrices) * (threads // 32))


def resource_pipeline(schedule, m, n, k, dtype, out):
    require(schedule["dtype"] == dtype and schedule["useful_flops"] == 2 * m * n * k,
            "semantic matrix domain and lowered active-warp work disagree")
    require(out == "float32", "matrix pipeline accumulator must be FP32")
    def cube(count):
        # Combining independent instructions along M conserves padding for the
        # supported machine shapes; the caller checks configured granularity.
        a, b, c = schedule["mnk"]
        return dict(id="matrix", kind="cube", dtype=dtype, output_dtype=out,
                    mnk=[a * count * schedule["warps"], b, c])
    fill = dict(id="first_operands", kind="port", port="MATRIX_TSM_READ", bytes=schedule["first_read_bytes"])
    steady = []
    remaining = schedule["read_bytes"] - schedule["first_read_bytes"]
    if remaining:
        steady.append(dict(id="remaining_operands", kind="port", port="MATRIX_TSM_READ", bytes=remaining))
    count = schedule["mma_per_warp"] - schedule["drain_mma_per_warp"]
    if count:
        steady.append(cube(count))
    return dict(execution="pipeline", operations=[fill], steady_operations=steady,
                drain_operations=[cube(schedule["drain_mma_per_warp"])],
                evidence="lower-IR fragment definitions/uses; first operand packet, conserved resource steady work, final consumer wave; basic roofline, not instruction scheduling")
