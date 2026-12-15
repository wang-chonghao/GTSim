"""Translate validated tile operations into resource demands and dependency timers."""
from dataclasses import dataclass
from functools import cached_property
from math import prod

from gtsim_region_calibration import pointwise_delays
from gtsim_region_schema import BITS, fields, integer, label, number, ordered_graph, require


@dataclass(frozen=True)
class Operation:
    name: str
    depends: tuple
    service: dict
    tail: float
    work: dict
    source: str
    memory: object = None


def operation(raw, profile):
    fields(
        raw,
        (
            "id",
            "kind",
            "depends",
            "op",
            "lane_ops",
            "compare_steps",
            "mask_steps",
            "semantic_op",
            "semantic_elements",
            "dtype",
            "output_dtype",
            "elements",
            "mnk",
            "port",
            "bytes",
            "cycles",
            "source",
            "access",
            "allocation",
            "ranges",
            "shift",
            "path",
            "grain_mode",
            "fragments",
            "accumulators",
            "commands",
            "request_bytes",
            "repeat",
            "logical_bytes",
            "conversion_pack",
            "rounding_groups",
            "replicas",
        ),
        ("id", "kind"),
    )
    name = label(raw["id"])
    deps = tuple(raw.get("depends", []))
    for dep in deps:
        label(dep)
    kind = raw["kind"]
    common = {"id", "kind", "depends"}
    if kind == "mask_chain":
        # Annotated path length only. The matching SIMD service remains
        # on the parallel work edge. No additional FU reservation.
        keys = ("compare_steps", "mask_steps", "source")
        fields(raw, common | set(keys), keys)
        compares = integer(raw["compare_steps"], "serial compares", 1)
        controls = integer(raw["mask_steps"], "execution mask instructions", 1)
        policy = profile.calibration
        require(policy is not None, "mask_chain requires the calibrated model")
        tail = compares * policy.simd_cycles + controls * policy.mask_issue_cycles
        return Operation(name, deps, {}, tail if policy.dependency_latency else 0, {}, label(raw["source"]))
    if kind == "copy_command":
        fields(raw, common | {"commands"}, ("commands",))
        count = integer(raw["commands"], "copy commands", 1)
        if profile.basic:
            return Operation(name, deps, {}, 0, {"copy_commands": count}, "ordering only; no command cost")
        return Operation(
            name,
            deps,
            {
                "cu:COPY_COMMAND": count
                * profile.rate("copy_command_interval_cycles")
                / profile.count("copy_command_instances_per_cu")
            },
            profile.latency("copy_setup_cycles"),
            {"copy_commands": count},
            "device.cfg copy command/setup approximation",
        )
    if kind == "memory":
        fields(
            raw,
            common
            | {"access", "allocation", "ranges", "shift", "path", "request_bytes", "repeat", "logical_bytes"},
            ("access", "allocation", "ranges", "path"),
        )
        require(
            raw["access"] in ("read", "write", "atomic_add") and raw["path"] in ("kvd", "l2"),
            "unsupported memory access/path",
        )
        label(raw["allocation"])
        if "request_bytes" in raw:
            integer(raw["request_bytes"], "source request bytes", 1)
        require(isinstance(raw["ranges"], list) and raw["ranges"], "memory access requires ranges")
        last = -1
        for lo, hi in raw["ranges"]:
            integer(lo, "range begin")
            integer(hi, "range end", 1)
            require(
                last <= lo < hi,
                "memory ranges must be sorted and disjoint; repeated atomics must remain separate",
            )
            if raw["access"] == "atomic_add":
                require(lo % 4 == hi % 4 == 0, "atomic_add requires aligned FP32 ranges")
            last = hi
        shift = raw.get("shift", [0] * 5)
        require(
            len(shift) == 5 and all(type(x) is int for x in shift),
            "memory shift must contain x/y/z/iteration/lane byte coefficients",
        )
        size = sum(hi - lo for lo, hi in raw["ranges"]) * integer(
            raw.get("repeat", 1), "access multiplicity", 1
        )
        return Operation(
            name,
            deps,
            {},
            0,
            {
                "requested_bytes:" + raw["access"]: size,
                "logical_bytes:"
                + raw["access"]: integer(raw.get("logical_bytes", size), "logical lane bytes"),
            },
            "effective-byte cache hierarchy",
            raw,
        )
    if kind == "vector_issue":
        fields(raw, common | {"lane_ops"}, ("lane_ops",))
        count = integer(raw["lane_ops"], "residual vector lane issues", 1)
        fu, rate, *_ = profile.vector("bitwise", "uint32", "uint32")
        require(fu == "SIMD", "unsupported issue proxy backend")
        return Operation(name, deps, {"cu:SIMD": count / rate}, 0,
                         {"pasm_extra_lane_ops": count}, "PASM residual SIMD issue proxy, uncalibrated")
    if kind == "vector":
        fields(
            raw,
            common
            | {"op", "dtype", "output_dtype", "elements", "grain_mode", "conversion_pack",
               "rounding_groups", "replicas", "semantic_op", "semantic_elements"},
            ("op", "dtype", "elements"),
        )
        dtype = raw["dtype"]
        output = raw.get("output_dtype", dtype)
        require(dtype in BITS and output in BITS, "unsupported vector dtype")
        elements = integer(raw["elements"], "elements per chunk", 1)
        pack = integer(raw.get("conversion_pack", 0), "conversion packing")
        fu, rate, grain, tail, unit, flops, key, source, lowered = profile.vector(
            raw["op"], dtype, output, pack
        )
        require(raw.get("grain_mode", "logical") in ("logical", "lowered"), "invalid vector granularity mode")
        if raw.get("grain_mode") == "lowered":
            grain = lowered
        groups = raw.get("rounding_groups", [elements])
        require(isinstance(groups, list) and groups, "rounding_groups must be nonempty")
        require(
            sum(integer(n, "rounding group", 1) for n in groups) == elements,
            "rounding_groups must partition the operation elements",
        )
        replicas = integer(raw.get("replicas", 1), "executing fragment replicas", 1)
        executed = replicas * sum(((n + grain - 1) // grain) * grain for n in groups)
        useful, useful_flops = elements, flops
        if "semantic_op" in raw or "semantic_elements" in raw:
            useful = integer(raw["semantic_elements"], "semantic lane count")
            require(useful <= executed, "semantic count exceeds physical execution")
            useful_flops = profile.vector(raw["semantic_op"], dtype, output, pack)[5]
        if profile.calibration:
            tail, evidence = profile.calibration.vector_delay(profile, key, fu, rate, executed / rate)
            source += "; dependency=" + evidence
        else:
            tail = profile.dependency(key, 1 / rate, tail)
        return Operation(
            name,
            deps,
            {f"cu:{fu}": executed / rate},
            tail,
            {
                "useful_elements": useful,
                "executed_elements": executed,
                "useful_flops": useful * useful_flops,
                "executed_flops": executed * flops,
            },
            f"{key}: {source}",
        )
    if kind == "cube":
        fields(raw, common | {"dtype", "output_dtype", "mnk", "fragments", "accumulators"}, ("dtype", "mnk"))
        mnk = raw["mnk"]
        require(isinstance(mnk, list) and len(mnk) == 3, "cube mnk must have three extents")
        for n in mnk:
            integer(n, "matrix extent", 1)
        key = f"cube.{raw['dtype']}.{raw.get('output_dtype', 'float32')}"
        require(key in profile.values, f"missing {key}")
        m, n, k, ii, latency, read, source = profile.values[key].split()
        shape = [integer(int(x), key, 1) for x in (m, n, k)]
        if profile.basic:
            peak_key = key.replace("cube.", "tile_peak.cube.", 1)
            peak, source = profile.values[peak_key].split()
            peak = number(float(peak), peak_key)
            require(peak > 0, "Cube peak must be positive")
            ii = 2 * prod(shape) / peak
            latency = ii
            if profile.calibration and profile.calibration.dependency_latency:
                spec = profile.values.get("dependency." + key)
                if spec:
                    units, interval, provenance = spec.split()
                    latency += max(0, number(float(interval), key) - integer(int(units), key, 1) * ii)
                    source += "; dependency=" + provenance
        else:
            ii, latency = number(float(ii), key, 1), number(float(latency), key, 1)
            latency = ii + profile.dependency(key, ii, max(0, latency - ii))
        fragments = prod((a + b - 1) // b for a, b in zip(mnk, shape))
        independent = ((mnk[0] + shape[0] - 1) // shape[0]) * ((mnk[1] + shape[1] - 1) // shape[1])
        depth = (mnk[2] + shape[2] - 1) // shape[2]
        useful = 2 * prod(mnk)
        if "fragments" in raw:
            require(mnk == shape, "fragment aggregate must match the configured minimum shape")
            fragments = integer(raw["fragments"], "fragment count", 1)
            independent = integer(raw.get("accumulators"), "independent accumulators", 1)
            require(fragments % independent == 0, "irregular accumulator reuse requires separate regions")
            depth = fragments // independent
            useful *= fragments
        service = {"cu:CUBE": fragments * ii}
        # For small MN, accumulator recurrence limits depth even without contention.
        # A private pacing constraint consumes no additional physical CU budget.
        recurrence = (depth - 1) * max(independent * ii, latency) + independent * ii
        if not profile.basic and recurrence > service["cu:CUBE"]:
            service["private:cube_recurrence"] = recurrence
        return Operation(
            name,
            deps,
            service,
            max(0, latency - ii) + (max(0, recurrence - fragments * ii) if profile.calibration else 0),
            {"fragments": fragments, "useful_flops": useful, "executed_flops": 2 * prod(shape) * fragments},
            f"{peak_key if profile.basic else key}: {source}",
        )
    if kind == "port":
        fields(raw, common | {"port", "bytes"}, ("port", "bytes"))
        size = integer(raw["bytes"], "bytes per chunk", 1)
        rates, tail = profile.port(raw["port"])
        return Operation(
            name,
            deps,
            {resource: size / rate for resource, rate in rates},
            tail,
            {f"bytes:{raw['port']}": size},
            "device.cfg explicit service; no cache lookup",
        )
    if kind == "delay":
        fields(raw, common | {"cycles", "source"}, ("cycles", "source"))
        cycles = number(raw["cycles"], "delay cycles")
        return Operation(name, deps, {}, 0 if profile.basic else cycles, {}, label(raw["source"]))
    raise ValueError(f"unsupported region operation {kind}; use the fine model for unsupported semantics")


@dataclass(frozen=True)
class Template:
    name: str
    view: str
    chunks: int
    operations: tuple
    bulk: dict
    drain: float
    work: dict
    evidence: str
    repetitions: int = 1
    drain_service: object = None
    pipeline_operations: tuple = ()

    @cached_property
    def graph(self):
        """Immutable adjacency is shared by all executing instances of this tile."""
        index = {op.name: i for i, op in enumerate(self.operations)}
        successors = [[] for op in self.operations]
        counts = tuple(len(op.depends) for op in self.operations)
        for i, op in enumerate(self.operations):
            for parent in op.depends:
                successors[index[parent]].append(i)
        return counts, tuple(tuple(s) for s in successors), tuple(i for i,n in enumerate(counts) if not n)

    @cached_property
    def serial_compute_stages(self):
        """Count service stages sharing a single backend in a streamed tile."""
        if not self.bulk and not self.drain_service:
            return 0
        services = [op.service for op in self.operations] + [self.bulk, self.drain_service or {}]
        stages = [COMPUTE_BACKENDS.intersection(r for r, w in service.items() if w)
                  for service in services]
        return sum(bool(stage) for stage in stages) if len(set().union(*stages)) == 1 else 0


COMPUTE_BACKENDS = frozenset(("cu:CUBE", "cu:SIMD", "cu:SFU", "cu:SHFL"))


def template(raw, profile, views):
    fields(
        raw,
        (
            "id",
            "view",
            "chunks",
            "operations",
            "execution",
            "evidence",
            "copy",
            "drain_cycles",
            "drain_source",
            "recurrence_cycles",
            "recurrence_source",
            "recurrence",
            "dependency_scope",
            "steady_operations",
            "drain_operations",
        ),
        ("id", "view", "chunks", "operations", "execution", "evidence"),
    )
    name = label(raw["id"])
    if "copy" in raw:
        copy = raw["copy"]
        fields(copy, ("origin", "kind"), ("origin", "kind"))
        label(copy["origin"])
        require(copy["kind"] in ("sync", "async", "aiu"), "invalid global-to-TSM transfer kind")
        path = "kvd" if copy["kind"] == "sync" else "l2"
        require(all(op.get("path") == path and op.get("access") == "read"
                    for op in raw["operations"] if op["kind"] == "memory"), "copy route mismatch")
    require(raw["view"] in views, f"unknown template view {raw['view']}")
    chunks = integer(raw["chunks"], "chunks", 1)
    require(
        raw["execution"] in ("stream", "chunk_stream") or (raw["execution"] in ("dag", "pipeline") and chunks == 1),
        "multiple chunks require an explicit stream assertion; use loop regions for sequential work",
    )
    operations = tuple(operation(op, profile) for op in raw["operations"])
    require(
        chunks == 1 or raw["execution"] == "chunk_stream" or not any(op.memory for op in operations),
        "cached memory must be explicit region events, not pooled steady work",
    )
    names = [op.name for op in operations]
    require(names and len(set(names)) == len(names), "empty/duplicate operation IDs")
    order = ordered_graph(names, {op.name: op.depends for op in operations})
    require(raw.get("dependency_scope", "complete") in ("complete", "elementwise"), "unknown dependency scope")
    operations = pointwise_delays(operations, raw, profile.calibration)
    bulk, work = {}, {}
    pipeline = raw["execution"] == "pipeline"
    require(pipeline or not any(k in raw for k in ("steady_operations", "drain_operations")),
            "pipeline service stages require execution=pipeline")
    require(not pipeline or (profile.basic and not any(k in raw for k in
            ("recurrence", "recurrence_cycles", "drain_cycles"))),
            "resource pipelines require the basic model and explicit service stages")
    repetitions = 1 if raw["execution"] == "chunk_stream" else chunks
    require(
        raw["execution"] != "chunk_stream"
        or not any(k in raw for k in ("recurrence", "recurrence_cycles", "drain_cycles")),
        "explicit chunk DAGs carry their own recurrence and drain dependencies",
    )
    for op in operations:
        for resource, value in op.service.items():
            if not resource.startswith("private:"):
                bulk[resource] = bulk.get(resource, 0) + (repetitions - 1) * value
        for unit, value in op.work.items():
            work[unit] = work.get(unit, 0) + repetitions * value
    drain_service, pipeline_tail, pipeline_operations = {}, 0, []
    if pipeline:
        # The frontend proves a streamable region. Its first packet retains
        # ordinary dependencies; steady work shares the real resource pools;
        # the final consumers run after the last transfer. No cache events or
        # arbitrary dependency edges may be silently pooled here.
        require(raw.get("drain_operations"), "pipeline needs explicit final consumers")
        require(all(op.memory is None for op in operations), "pipeline fill cannot hide cache events")
        for field, service in (("steady_operations", bulk), ("drain_operations", drain_service)):
            for item in raw.get(field, []):
                require(item.get("kind") in ("port", "cube", "vector") and not item.get("depends"),
                        "pipeline stages only accept dependency-free proven resource work")
                op = operation(item, profile)
                pipeline_operations.append(op)
                require(not any(r.startswith("private:") for r in op.service), "pipeline has private pacing")
                for resource, value in op.service.items():
                    service[resource] = service.get(resource, 0) + value
                for unit, value in op.work.items():
                    work[unit] = work.get(unit, 0) + value
                if field == "drain_operations":
                    pipeline_tail = max(pipeline_tail, op.tail)
    recurrence = number(raw.get("recurrence_cycles", 0), "recurrence_cycles")
    if recurrence:
        label(raw.get("recurrence_source"))
    # Explicit legacy cycle overrides cannot introduce a fifth performance
    # parameter. Preserve the declared feedback, deriving its interval from
    # the actual service/arrival path instead.
    derive_recurrence = "recurrence" in raw or (profile.basic and recurrence > 0)
    if "recurrence" in raw:
        require(
            raw["recurrence"] == "first_result" and "recurrence_cycles" not in raw,
            "recurrence must be first_result, without a separate cycle override",
        )
    if derive_recurrence:
        finish = {}
        by_name = {op.name: op for op in operations}
        for op_name in order:
            op = by_name[op_name]
            finish[op_name] = (
                max((finish[d] for d in op.depends), default=0)
                + max(op.service.values(), default=0)
                + op.tail
            )
        recurrence = max(finish.values())
    if recurrence:
        bulk["private:stream_recurrence"] = (chunks - 1) * recurrence
    drain = number(raw.get("drain_cycles", 0), "drain_cycles")
    if drain:
        label(raw.get("drain_source"))
    if profile.basic:
        drain = 0
    if pipeline:
        drain = pipeline_tail
    return Template(
        name,
        raw["view"],
        chunks,
        operations,
        {r: w for r, w in bulk.items() if w},
        drain,
        work,
        label(raw["evidence"]),
        repetitions,
        drain_service,
        tuple(pipeline_operations),
    )
