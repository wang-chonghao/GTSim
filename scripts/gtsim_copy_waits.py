"""Bind reviewed SDK disassembly to a sealed tile bundle, then recover copy groups."""

import base64
import gzip
import hashlib
import json
from math import prod
from pathlib import Path
import re

from gtsim_region_model import require
from gtsim_tile_export import digest


PARSER_VERSION = "copy-waits-v4"
EVIDENCE = Path(__file__).resolve().parents[1] / "configs/compiler-evidence"


def precision_arguments(parser):
    parser.add_argument("--dsl-precision", choices=("standard", "pasm"), default="standard")
    parser.add_argument("--pasm-file", type=Path, help="reviewed .s or .s.gz, or directory of bundle-keyed pairs")
    parser.add_argument("--pasm-receipt", type=Path, help="reviewed JSON manifest (default: sibling .json)")


def precision_flags(args):
    flags = ["--dsl-precision", args.dsl_precision]
    if args.pasm_file:
        flags.extend(["--pasm-file", str(args.pasm_file.resolve())])
    if args.pasm_receipt:
        flags.extend(["--pasm-receipt", str(args.pasm_receipt.resolve())])
    return flags


def evidence_paths(bundle_hash, pasm_file=None, pasm_receipt=None):
    require(re.fullmatch("[0-9a-f]{64}", bundle_hash), "invalid copy evidence bundle hash")
    path = Path(pasm_file) if pasm_file else EVIDENCE
    if not pasm_file and not path.is_dir():
        path = Path(__file__).resolve().parents[1] / "share/gtsim/configs/compiler-evidence"
    if path.is_dir():
        path = path / (bundle_hash + ".s.gz")
    stem = path.with_suffix("") if path.suffix == ".gz" else path
    return path, Path(pasm_receipt) if pasm_receipt else stem.with_suffix(".json")


def read_evidence(bundle_hash, precision, pasm_file=None, pasm_receipt=None):
    if precision == "standard":
        require(not pasm_file and not pasm_receipt, "PASM inputs require --dsl-precision pasm")
        return None
    require(precision == "pasm", "unknown DSL precision")
    path, manifest = evidence_paths(bundle_hash, pasm_file, pasm_receipt)
    # Family DSLs must remain replayable without the original file system.
    return dict(assembly=base64.b64encode(path.read_bytes()).decode(),
                receipt=base64.b64encode(manifest.read_bytes()).decode())


def signature(semantic):
    return [dict(dtype=semantic.data(b)["dtype"],
                 shape=[semantic.scalar(n, {}) for n in semantic.data(semantic.data(b)["shape"])])
            for b in semantic.data(semantic.fn["buffer_map"])[1::2]]


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate receipt key {key}")
        result[key] = value
    return result


def bind_evidence(bundle, semantic, device, implementation, evidence):
    provenance = bundle["provenance"]
    metadata = dict(mode="standard", parser=PARSER_VERSION, bundle_sha256=bundle["bundle_sha256"],
                    kernel=device.kernel, target=provenance["target"],
                    tilelang=provenance["compiler_commit"])
    if evidence is None:
        return dict(metadata, cache_key=digest(metadata)), {}
    asm = base64.b64decode(evidence["assembly"], validate=True)
    if asm.startswith(b"\x1f\x8b"):
        asm = gzip.decompress(asm)
    raw = base64.b64decode(evidence["receipt"], validate=True)
    receipt = json.loads(raw, object_pairs_hook=unique_keys)
    metadata.update(mode="pasm", pasm_sha256=hashlib.sha256(asm).hexdigest(),
                    receipt_sha256=hashlib.sha256(raw).hexdigest())
    for key in ("bundle_sha256", "pasm_sha256", "target", "tilelang"):
        require(receipt[key] == metadata[key], f"PASM receipt {key} mismatch")
    require(receipt["schema"] == "gtsim.copy-receipt.v1" and receipt["sdk"] and receipt["options"],
            "missing PASM compilation provenance")
    require(device.kernel in receipt["kernels"], "PASM kernel binding missing")
    entry = receipt["kernels"][device.kernel]
    require(entry["parameters"] == signature(semantic), "PASM parameter shape/dtype mismatch")
    lines = asm.decode().splitlines()
    require(isinstance(receipt["sdk"], str) and receipt["sdk"].startswith("hgcc ")
            and any("clang version" in line and "(" + receipt["sdk"][5:] + ")" in line for line in lines),
            "PASM SDK signature mismatch")
    options = receipt["options"]
    if isinstance(options, dict):
        require(options.get("tilelang") == provenance["pass_configs"] and options.get("sdk"),
                "PASM compiler options mismatch")
        flags = options["sdk"]
        if isinstance(flags, (str, list)):
            arches = [v for v in (flags.split() if isinstance(flags, str) else flags)
                      if isinstance(v, str) and v.startswith("-arch=")]
            require(all(v == "-arch=" + metadata["target"] for v in arches),
                    "PASM architecture option mismatch")
    else:
        require(isinstance(options, str) and "-arch=" + metadata["target"] in options.split(),
                "PASM architecture option mismatch")
    symbol = re.escape(device.kernel)
    starts = [i for i, line in enumerate(lines, 1) if re.match(rf"^\s*{symbol}:\s*(?:;.*)?$", line)]
    require(len(starts) == 1, "missing or ambiguous PASM function symbol")
    start = starts[0]
    end = next((i for i, line in enumerate(lines[start:], start+1)
                if re.match(r"^\s*(?:\.(?:size|section|kernel|type|globl)\s|[a-zA-Z_]\w*:(?!\w))", line)
                and not re.match(r"^\s*BB\d+_\d+:", line)), len(lines)+1)
    metadata.update(sdk=receipt["sdk"], options=receipt["options"], parameters=entry["parameters"])
    metadata["mapping"] = receipt.get("mapping")
    metadata["cache_key"] = digest(metadata)
    plans = {}
    intervals = []
    for origin, spec in entry["copies"].items():
        require(origin in implementation["operations"], f"unknown PASM origin {origin}")
        first, last = spec["lines"]
        require(start < first <= last < end, f"{origin}: PASM range outside kernel")
        # Interleaved copies may share a wait, never a payload
        # instruction. Ordinary contiguous slices remain exclusively owned.
        interleaved = 'pair' in spec or 'pairs' in spec
        if interleaved:
            from gtsim_sdk_pairs import payload_lines
            owned = payload_lines(spec)
        else:
            owned = [(first,last)]
        require(all(hi < a or lo > b for lo,hi in owned for a,b in intervals),
                "overlapping PASM ranges")
        intervals.extend(owned)
        operation = implementation["operations"][origin]
        require(spec["device_nodes"] == operation["device_nodes"] and operation["copy_kinds"],
                f"{origin}: device origin mismatch")
        require(spec["kind"] in ("sync", "async", "aiu"), "invalid reviewed transfer kind")
        if spec["kind"] == "sync":
            require(all(type(spec[k]) is int and spec[k] > 0 for k in ("warps", "rounds", "lane_bytes"))
                    and spec["allocation"] and len(spec["load_addresses"]) == spec["rounds"],
                    f"{origin}: missing reviewed copy geometry")
        try:
            if interleaved:
                from gtsim_sdk_pairs import paired
                plan = paired(lines, spec, start, end)
            else:
                require("active_threads" not in spec, "masked transfer requires paired evidence")
                plan = parse_schedule(lines[first-1:last], spec)
            if spec["kind"] == "sync":
                plan["addresses"] = warp_ranges(device, spec, implementation["threads"])
        except RegisterConflict as exc:
            plan = dict(reason=str(exc), conflict=exc.details)
        except ValueError as exc:
            plan = dict(reason=str(exc))
        plans[origin] = dict(spec=spec, **plan)
    from gtsim_sdk_refine import verify_supplements
    refinements = verify_supplements(entry, lines, start, end, implementation, intervals, device)
    require(not (plans.keys() & refinements.keys()), "duplicate PASM origin")
    metadata["refinements"] = refinements
    kernel_text = "\n".join(lines[start-1:end-1])
    headers = [i for i, line in enumerate(lines[:start-1]) if line.strip().startswith(".kernel ")]
    header = ""
    if headers and lines[headers[-1]].split() == [".kernel",device.kernel]:
        header = "\n".join(lines[headers[-1]:start-1])
    metadata["register_evidence"] = dict(
        vgpr=re.findall(r"\.r\.vreg_number\s+(\d+)", header),
        stack=re.findall(r"\.e\.stack_size\s+(\d+)", header),
        spill_annotations=len(re.findall(r"\d+-byte (?:Folded )?(?:Spill|Reload)", kernel_text)),
        scope="static annotations only; no implicit occupancy changes or spill charges")
    return metadata, plans


LOAD = re.compile(r"vmem\.ld\.b(8|16|32|64)(?:x(\d+))?(?:\.sign)?")
STORE = re.compile(r"tsm\.st\.b(8|16|32|64)(?:x(\d+))?")
REG = re.compile(r"vreg(?:\[(\d+):(\d+)\]|(\d+))")
# Only these side instructions have reviewed effects within a copy slice.
ALU = set("""s.and.b32 s.add.i32 s.shll.b32 s.cnvt.u32.u16 s.cnvt.u64.u32 s.mulw.u64.u32 s.mull.i32
v.bfe.b32 v.cmp.eq.i32 v.cnvt.bf16.f32.rtte v.cnvt.u64.u32 v.cnvt.i64.i32 v.xor.b32 v.mov.v2s s.mov.b64 s.mov.b32 s.or.b32 s.lop.emsk v.mov.b32 v.madl.i32 v.shll.b32 v.and.b32
v.or.b32 v.cmp.gt.i32 v.shrl.b32 v.lop3.b32 v.add.co.u32 v.add.ci.u32 v.madw.i64.i32
v.cnvt.f32.bf16 v.cnvt.tf32.f32.rtta v.cnvt.u32.u16 v.cmp.eq.i16""".split())


def registers(token):
    match = REG.fullmatch(token)
    require(match, "unsupported vector register")
    lo, hi = int(match[1] or match[3]), int(match[2] or match[3])
    require(0 <= hi-lo < 32, "invalid register range")
    return set(range(lo, hi+1))


OPERAND = re.compile(r"\b([vs]reg)(?:\[(\d+):(\d+)\]|(\d+))(?!\w)|\bemsk\b")


def operand_registers(text):
    """Expand physical words. A subword read still consumes the entire defining word."""
    result = set()
    for match in OPERAND.finditer(text):
        if match[0] == "emsk":
            result.add("emsk")
            continue
        lo = int(match[2] or match[4])
        hi = int(match[3] or match[4])
        require(0 <= hi - lo < 32, "unsupported register range")
        result.update(f"{match[1]}{i}" for i in range(lo, hi + 1))
    return result


class RegisterConflict(ValueError):
    def __init__(self, reason, producer, consumer, words):
        self.details = dict(producer_line=producer, consumer_line=consumer, registers=sorted(words))
        source = "unresolved source" if producer is None else f"load at {producer}"
        via = f" via {', '.join(sorted(words))}" if words else ""
        super().__init__(f"{reason}: {source} -> consumer at {consumer}{via}")


class RegisterFlow:
    """Track reaching values separately from outstanding requests and pending stores."""

    def __init__(self, spec):
        self.values = {}
        self.loads = {}
        # A standalone synthetic block starts with independent function arguments.
        # A slice of an actual kernel must attest every external address input.
        self.inputs = spec.get("address_live_ins")
        if self.inputs is not None or (spec["kind"] == "sync" and "device_nodes" in spec):
            require(isinstance(self.inputs, list) and all(isinstance(x, str) for x in self.inputs),
                    "missing or invalid address live-in list")
            self.inputs = set(self.inputs)
        self.used_inputs = set()

    def read(self, words, line, *, address=False):
        # Each word carries the set of loads and external inputs contributing to it.
        sources = {}
        for word in sorted(words):
            for source in self.values.get(word, (word,)):
                sources.setdefault(source, set()).add(word)
        for source in sorted(sources, key=lambda item: (isinstance(item, str), item)):
            used = sources[source]
            if isinstance(source, int):
                producer = self.loads[source]
                if "wait" not in producer:
                    raise RegisterConflict("RAW before proven wait", source, line, used)
                if address:
                    raise RegisterConflict("runtime address cannot be mapped to IR", source, line, used)
            elif address:
                self.used_inputs.add(source)
                if self.inputs is not None and source not in self.inputs:
                    raise RegisterConflict("unreviewed address input", None, line, {source})
        return set(sources)

    def unknown_effect(self, op, args, line):
        words = operand_registers(args)
        producers = {source for word in words for source in self.values.get(word, ())
                     if isinstance(source, int)}
        producer = max(producers, default=None)
        if producer is not None:
            words = {word for word in words if producer in self.values.get(word, ())}
        raise RegisterConflict(f"unknown register effect of {op}", producer, line, words)

    def define(self, words, sources, line, active):
        for word in words:
            if word.startswith("vreg") and int(word[4:]) in active:
                raise RegisterConflict("live copy register overwritten",
                                       active[int(word[4:])]["line"], line, {word})
            for source in self.values.get(word, ()):
                if isinstance(source, int) and "wait" not in self.loads[source]:
                    raise RegisterConflict("pending load overwritten", source, line, {word})
            self.values[word] = sources

    def load(self, item, address, active):
        line = item["line"]
        self.read(operand_registers(address) | {"emsk"}, line, address=True)
        # Reject indirect/unknown register syntax rather than treating it as a constant.
        rest = OPERAND.sub("", address)
        rest = re.sub(r"\b0x[0-9a-fA-F]+\b|\.(?:reuse|lo|hi)\b", "", rest)
        if re.search(r"[a-zA-Z_]", rest):
            self.unknown_effect("load address", address, line)
        self.loads[line] = item
        self.define(operand_registers(item["reg"]), {line}, line, active)

    def alu(self, op, args, line, active):
        dest, comma, operands = args.partition(",")
        if not comma or not OPERAND.fullmatch(dest.strip()):
            self.unknown_effect(op, args, line)
        inputs = operand_registers(operands)
        outputs = operand_registers(dest)
        residual = OPERAND.sub("", operands)
        residual = re.sub(r"\bc?0x[0-9a-fA-F]+\b|\.(?:reuse|lo|hi)\b", "", residual)
        if re.search(r"[a-zA-Z_]", residual):
            self.unknown_effect(op, args, line)
        if op == "v.add.ci.u32":
            inputs.add("carry")
        if op == "v.add.co.u32":
            outputs.add("carry")
        if op == "s.lop.emsk":
            # Save the old mask in the explicit destination and update the implicit mask.
            self.define(outputs, self.read({"emsk"}, line), line, active)
            inputs.add("emsk")
            outputs = {"emsk"}
        sources = self.read(inputs, line)
        # Even a zeroing instruction must wait for its input before it can issue.
        if op == "v.and.b32" and re.fullmatch(r"\s*vreg\d+,\s*0(?:x0+)?\s*", operands):
            sources = set()
        self.define(outputs, sources, line, active)


def parse_schedule(lines, spec):
    """Analyze one reviewed straight-line slice, including unrelated vector loads.

    A register belongs to this copy only if its exact defining load reaches a
    matching store. A nonzero threshold proves a prefix only for a manifest
    attesting ordered vector-load retirement. Otherwise stop at that boundary.
    """
    start = spec["lines"][0]
    pending, active, groups, waits = [], {}, [], []
    issued, stores, epoch = [], [], 0
    unrelated = set(spec.get("unrelated_loads", ()))
    seen = set()
    kind = spec["kind"]
    flow = RegisterFlow(spec)
    require(kind in ("sync", "async", "aiu"), "unknown PASM route")
    for line_no, raw in enumerate(lines, start):
        line = raw.split(";", 1)[0].strip()
        if not line or line.startswith((".loc\t", ".loc ", ".file\t", ".file ")) or line.endswith(":"):
            continue
        op, _, args = line.expandtabs().partition(" ")
        args = args.strip()
        reg = args.partition(",")[0].strip()
        if op.startswith(("vmem.aiu.ld.tsm.", "vmem.ld.tsm.")):
            route = "aiu" if op.startswith("vmem.aiu.") else "async"
            require(kind == route, "mixed or unexpected direct transfer")
            if route == "async":
                direct = re.fullmatch(r"vmem\.ld\.tsm\.(?:zfill\.)?b(8|16|32|64)(?:x(\d+))?(?:\.kp\d+)?", op)
                require(direct and int(direct[1]) * int(direct[2] or 1) == 8 * spec["lane_bytes"]
                        and "@" in args, "unverified async transfer")
            else:
                require(re.fullmatch(r"vmem\.aiu\.ld\.tsm\.l\d+\.p\d+\.\dd\.b\d+\.kp\d+(?:\.pref\d+)?", op)
                        and "sreg" in args, "unverified AIU transfer")
            issued.append(line_no)
            continue
        if op == "s.cbr.az":
            flow.read({"emsk"}, line_no, address=True)
            target = args.split(",")[-1].strip() + ":"
            # Reviewed bounds guards jump over a single predicated load.
            following = lines[line_no-start+1:]
            stop = next((i for i,s in enumerate(following) if s.strip().startswith(target)), None)
            require(spec.get("full_tile_guards") is True and re.fullmatch(r"emsk,\s*BB\d+_\d+", args)
                    and stop is not None and
                    sum(s.strip().startswith("vmem.ld.") for s in following[:stop]) == 1 and
                    not any(s.strip().startswith(("s.wait","tsm.","s.cbr")) for s in following[:stop]),
                    "unproved control flow")
            continue
        if op in ALU:
            flow.alu(op, args, line_no, active)
            continue
        if op == "v.reg.dchk":
            require(re.fullmatch(r"vreg0,\s*!vreg\d+,\s*vreg0,\s*vreg0", args),
                    f"unknown register check at {line_no}")
            continue
        if op in ("s.nop", "vmem.fence.blk", "s.blksyn.defer"):
            continue
        if op == "s.wait":
            if args in ("pipe_flush", "vmem_fence_blk", "tsmcnt(0)"):
                continue
            match = re.fullmatch(r"vldcnt\((\d+)\)", args)
            require(match, f"unsupported compound wait at {line_no}")
            count = int(match[1])
            if count:
                require(spec.get("counter") == "ordered_vector_loads", "unproved nonzero counter semantics")
            done = max(0, len(pending)-count)
            for item in pending[:done]:
                item["wait"] = line_no
                item["threshold"] = count
            waits.append(dict(line=line_no, threshold=count, completed=[x["line"] for x in pending[:done]]))
            if any(item["copy"] for item in pending[:done]):
                epoch += 1
            del pending[:done]
            continue
        load, store = LOAD.fullmatch(op), STORE.fullmatch(op)
        if not (load or store):
            flow.unknown_effect(op, args, line_no)
        width = int((load or store)[1]) * int((load or store)[2] or 1) // 8
        regs = registers(reg)
        require(len(regs) == (width+3)//4, "register width mismatch")
        if load:
            # Non-copy reads (including spill reloads) still advance vldcnt.
            copy = line_no not in unrelated
            if not copy:
                seen.add(line_no)
            item = dict(line=line_no, copy=copy, epoch=epoch, reg=reg, width=width)
            flow.load(item, args.partition(",")[2], active)
            pending.append(item)
            if copy:
                require(kind == "sync" and width == spec["lane_bytes"], "load path/width mismatch")
                require(re.search(r"\[.+\]\s*@[vs]reg", args), "unverified load address")
                addresses = spec.get("load_addresses")
                if addresses is not None:
                    require(len(issued) < len(addresses) and args.partition(",")[2].strip() == addresses[len(issued)],
                            "unreviewed load address expression")
                issued.append(item)
                for r in regs:
                    active[r] = item
        else:
            flow.read(operand_registers(reg), line_no)
            flow.read(operand_registers(args.partition(",")[2]), line_no, address=True)
            item = active.get(min(regs))
            require(item and item["reg"] == reg and item["width"] == width and "wait" in item,
                    "store without matching completed load")
            require("[" in args.partition(",")[2], "unverified store address")
            if item["threshold"]:
                require(item["wait"] + 1 == line_no, "missing immediate nonzero-wait consumer")
            item["store"] = line_no
            stores.append(item)
            for r in regs:
                del active[r]
    require(seen == unrelated, "unmatched unrelated load annotations")
    if kind != "sync":
        require(issued, "missing direct transfer")
        return dict(path_verified=True)
    require(not active and len(issued) == spec["rounds"] and stores == issued and issued,
            "missing, reordered or unconsumed copy loads")
    for index, item in enumerate(issued):
        if not groups or groups[-1]["epoch"] != item["epoch"]:
            groups.append(dict(epoch=item["epoch"], rounds=[], loads=[], stores=[], waits=[]))
        group = groups[-1]
        group["rounds"].append(index)
        group["loads"].append(item["line"])
        group["stores"].append(item["store"])
        group["waits"].append(item["wait"])
        group.setdefault("registers", []).append(item["reg"])
        group["bytes_per_warp"] = len(group["rounds"]) * spec["lane_bytes"] * 32
    if any(max(a["waits"]) >= min(b["loads"]) for a,b in zip(groups, groups[1:])):
        # A rolling vldcnt window may retire A while B is still in flight.
        # Preserve per-warp completion gates without joining outstanding B.
        # An unmodelled counter producer makes this schedule ambiguous.
        require(not unrelated and spec.get("counter") == "ordered_vector_loads",
                "unproved rolling load counter")
        def completed(before):
            return [i for i,x in enumerate(issued) if x["wait"] < before]

        groups = [dict(epoch=x["epoch"], rounds=[i], loads=[x["line"]],
                       stores=[x["store"]], waits=[x["wait"]], registers=[x["reg"]],
                       bytes_per_warp=spec["lane_bytes"]*32,
                       issue_after=completed(x["line"]), store_after=completed(x["store"]))
                  for i,x in enumerate(issued)]
    return dict(groups=groups, waits=waits, path_verified=True, address_inputs=sorted(flow.used_inputs))


def warp_ranges(ir, spec, threads):
    """Evaluate the reviewed unrolled load at the tile origin, preserving holes."""
    from gtsim_tilelang import dtype_shape, ELEMENT_BITS
    from gtsim_region_memory import union

    require(threads == spec["warps"] * 32 and len(spec["device_nodes"]) == 1,
            "unsupported warp layout or cloned origin")
    body = ir.data(spec["device_nodes"][0])["body"]
    stmts = list(ir.statements(body))
    loops = [ir.data(i) for i in stmts if ir.kind(i) == "tirx.For"]
    stores = [ir.data(i) for i in stmts if ir.kind(i) == "tirx.BufferStore"]
    require(len(stores) == 1 and (len(loops) == 1 or (not loops and spec["rounds"] == 1)), "expected one unrolled store")
    loop = loops[0] if loops else None
    require(loop is None or ir.scalar(loop["extent"], {}) == spec["rounds"] and ir.scalar(loop["min"], {}) == 0
            and loop["kind"] == 3 and not loop.get("step"), "unverified copy loop")
    load = ir.data(stores[0]["value"], "tirx.BufferLoad")
    indices = ir.data(load["indices"])
    require(len(indices) == 1, "expected flattened device addresses")
    guards = [ir.data(i) for i in stmts if ir.kind(i) == "tirx.IfThenElse"]
    masked = "active_threads" in spec
    require(len(guards)==int(masked) and not load.get("predicate") and not stores[0].get("predicate"),
            "unverified predicate or active-lane guard")
    ramp = ir.data(indices[0]) if ir.kind(indices[0]) == "tirx.Ramp" else None
    dtype, lanes = dtype_shape(load["dtype"])
    bits = ELEMENT_BITS[dtype]
    require((ramp is None and lanes == 1 or ramp is not None and ir.scalar(ramp["stride"], {}) == 1
             and ir.scalar(ramp["lanes"], {}) == lanes) and lanes * bits == 8 * spec["lane_bytes"],
            "device vector width mismatch")
    axes = {}
    for ref in ir.statements(ir.body):
        data = ir.data(ref)
        if ir.kind(ref) == "tirx.AttrStmt" and ir.data(data["attr_key"]) == "thread_extent":
            it = ir.data(data["node"])
            axes[ir.data(it["thread_tag"])] = (it["var"], ir.scalar(data["value"], {}))
    require(axes["threadIdx.x"][1] == threads, "expected one-dimensional thread layout")
    thread = axes["threadIdx.x"][0]
    if masked:
        guard = guards[0]
        cond = ir.data(guard["condition"], "tirx.LT")
        require(not guard["else_case"] and guard["then_case"] in stmts and
                ir.kind(guard["then_case"]) == "tirx.BufferStore" and cond["a"] == thread and
                ir.scalar(cond["b"], {}) == spec["active_threads"] and
                ir.data(stores[0]["indices"]) == [thread] and not ramp and not loop,
                "mask or scalar shared destination differs from device TIR")
    base = ramp["base"] if ramp else indices[0]
    env = {i: 0 for i in ir.expressions(base) if ir.kind(i) == "tirx.Var"}
    # The receipt attests that outer loop/CTA coordinates translate the whole
    # rectangle. Recheck the entire translated footprint at every use below.
    result = []
    for i in range(spec["rounds"]):
        if loop:
            env[loop["loop_var"]] = i
        row = []
        for warp in range(spec["warps"]):
            ranges = []
            for lane in range(32):
                env[thread] = warp * 32 + lane
                if masked and env[thread] >= spec["active_threads"]:
                    break
                addr = ir.scalar(base, env) * bits
                require(addr % 8 == 0, "unaligned lane")
                ranges.append((addr//8, addr//8 + spec["lane_bytes"]))
            row.append(union(ranges))
        result.append(row)
    first = min(a for row in result for warp in row for a,b in warp)
    return [[[[a-first,b-first] for a,b in warp] for warp in row] for row in result]


def lower_copy_waits(ops, plan):
    from gtsim_region_memory import union
    require(len(ops) == 2, "masked, converted or compound transfer")
    read, store = ops
    require(read["kind"] == "memory" and read["access"] == "read" and read["path"] == "kvd"
            and read["repeat"] == 1 and store["kind"] == "port" and store["port"] == "TSM"
            and store["depends"] == [read["id"]], "unproved load/store pair")
    spec = plan["spec"]
    require(read["allocation"] == spec["allocation"], "source allocation mismatch")
    start = read["ranges"][0][0]
    result, spans = [], []
    for index, group in enumerate(plan["groups"]):
        for warp in range(spec["warps"]):
            ranges = sorted([a+start,b+start] for i in group["rounds"]
                            for a,b in plan["addresses"][i][warp])
            size = sum(b-a for a,b in ranges)
            active = min(32, max(0, spec.get("active_threads",32*spec["warps"])-32*warp))
            require(size == len(group["rounds"]) * spec["lane_bytes"] * active, "partial warp footprint")
            if not active:
                continue
            spans.extend(ranges)
            name = f"ld{index}w{warp}"
            parents = group.get("issue_after", [index-1] if index else [])
            deps = [f"ld{i}w{warp}" for i in parents] or read["depends"]
            ready = [f"ld{i}w{warp}" for i in group.get("store_after", [index])]
            result.append(dict(read, id=name, depends=deps, ranges=ranges, logical_bytes=size))
            result.append(dict(store, id=f"st{index}w{warp}", depends=ready, bytes=size))
    # Non-overlap and equality of union AND multiplicity. The shift and repeat
    # are copied unchanged. A tail, broadcast or padded write fails closed.
    footprint = union(spans)
    require(footprint == union(read["ranges"]) and sum(b-a for a,b in footprint) == read["logical_bytes"] and
            sum(b-a for a,b in spans) == read["logical_bytes"] == store["bytes"]
            == sum(b-a for a,b in read["ranges"]), "copy address/byte multiplicity mismatch")
    return result


def summarize(metadata, entries):
    sites = {}
    for entry in entries:
        origin = entry["origin"]
        if origin not in sites:
            sites[origin] = dict(entry)
            continue
        site = sites[origin]
        require(site["kind"] == entry["kind"], "inconsistent copy path across specializations")
        if entry["allocation"] is not None:
            require(site["allocation"] in (None, entry["allocation"]), "inconsistent copy input")
            site["allocation"] = entry["allocation"]
        for field in ("read_bytes", "tsm_bytes", "covered_bytes", "instances", "zero_fill_elements",
                      "read_instances"):
            site[field] += entry[field]
        site["path_verified"] &= entry["path_verified"]
        if entry.get("reason"):
            site["reason"] = entry["reason"]
            if "conflict" in entry:
                site["conflict"] = entry["conflict"]
        if entry.get("groups"):
            for field in ("groups", "waits", "addresses", "group_count", "address_unit"):
                site[field] = entry[field]
    sync = [item for item in sites.values() if item["kind"] == "sync"]
    covered = sum(item["covered_bytes"] for item in sync)
    total = sum(item["read_bytes"] for item in sync)
    complete = sum(item["covered_bytes"] == item["read_bytes"] and item["path_verified"] and not item.get("reason") for item in sync)
    inputs = {}
    for site in sites.values():
        if site["allocation"] is not None:
            key = site["allocation"]
            inputs[key] = inputs.get(key, 0) + site["read_bytes"]
    if not sync:
        status = "not_applicable"
    elif not covered and complete != len(sync):
        status = "uncalibrated"
    elif complete < len(sync):
        status = "partial"
    else:
        status = "calibrated"
    return dict(metadata, status=status, sync_origins=len(sync), calibrated_origins=complete,
                input_read_bytes=inputs, tsm_bytes=sum(site["tsm_bytes"] for site in sites.values()),
                path_verified_origins=sum(bool(item["path_verified"]) for item in sites.values()),
                sync_bytes=total, covered_bytes=covered, origins=sites)


def calibrate(document, sites, metadata, plans):
    """Refine operations only. Keep every region, boundary and external edge."""
    entries = []
    templates = {t["id"]: t for t in document["templates"]}
    for phase in document["phases"]:
        for region in phase["regions"]:
            if region["id"] not in sites:
                continue
            site = sites[region["id"]]
            origin, kind = site["origin"], site["kind"]
            template = templates[region["template"]]
            ops = template["operations"]
            count = prod(document["grid"]) * phase["iterations"]
            size = sum(op["logical_bytes"] for op in ops if op["kind"] == "memory")
            written = sum(op["bytes"] for op in ops if op.get("port") == "TSM")
            reads = [op for op in ops if op["kind"] == "memory"]
            entry = dict(site, instances=count, read_bytes=size*count, tsm_bytes=written*count,
                         allocation=reads[0]["allocation"] if reads else None,
                         read_instances=count * sum(op["repeat"] for op in reads),
                         path_verified=False, group_count=0,
                         covered_bytes=0, zero_fill_elements=count*site["zero_fill_elements"])
            entries.append(entry)
            template["copy"] = dict(origin=origin, kind=kind)
            template["evidence"] += f"; global-to-TSM {kind}"
            plan = plans.get(origin)
            if not plan:
                if kind == "sync":
                    entry["reason"] = "SDK grouping unknown" if metadata["mode"] == "standard" else "no reviewed slice"
                continue
            spec = plan["spec"]
            entry["pasm_lines"] = spec["lines"]
            if plan.get("pair") or plan.get("pairs"):
                field = "pair" if plan.get("pair") else "pairs"
                entry[field] = plan[field]
                entry["active_threads"] = spec.get("active_threads",32*spec["warps"])
                entry["verification_scope"] = "copy path and source footprint; destination layout and cross-origin edges require review"
            if "address_inputs" in plan:
                entry["address_inputs"] = plan["address_inputs"]
            if "source_line" in spec:
                entry["source_line"] = spec["source_line"]
            if "counter" in spec:
                entry["counter_assumption"] = spec["counter"]
            if kind == "sync" and spec["kind"] == kind and reads:
                require(entry["allocation"] == spec["allocation"], f"{origin}: PASM input binding mismatch")
            if plan.get("reason") or plan["spec"]["kind"] != kind:
                entry["reason"] = plan.get("reason", "IR/PASM path mismatch")
                if "conflict" in plan:
                    entry["conflict"] = plan["conflict"]
                continue
            entry["path_verified"] = True
            if kind != "sync":
                continue
            try:
                refined = lower_copy_waits(ops, plan)
            except ValueError as exc:
                entry["reason"] = str(exc)
                continue
            template["operations"] = refined
            entry.update(groups=plan["groups"], waits=plan["waits"], addresses=plan["addresses"],
                         group_count=len(plan["groups"]), address_unit="relative byte intervals [round][warp]",
                         covered_bytes=size*count)
            template["evidence"] += "; SDK wait groups"
    document["analysis"]["copy_calibration"] = summarize(metadata, entries)
