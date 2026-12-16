"""Build tile regions from pre-materialization semantics and physical evidence.

The shared affine/range evaluator is reused, not the device instruction walker.
Tile copy/GEMM/reduction operations remain aggregate operations. Logical parallel
domains are used for expression footprints; neither warps nor CTA grids expand.
"""

from collections import defaultdict
from copy import deepcopy
from itertools import product
from math import prod

from gtsim_region_model import require
from gtsim_region_tir import Extractor, Address, BoundValue, ZERO, SpecializationRequired
from gtsim_region_pipeline import infer_pipeline
from gtsim_region_aggregate import aggregate_register_chains
from gtsim_matrix_pipeline import resource_pipeline
from gtsim_tilelang import ELEMENT_BITS, INTEGER_TYPES, dtype_shape
from gtsim_tile_bundle import validate, select_kernel, prepare_semantic, implementation_summary
from gtsim_scalar import ScalarEvaluator
from gtsim_region_samples import RegisterSamples
from gtsim_reduction_groups import ReductionGroups, fragment_slots
from gtsim_copy_waits import bind_evidence, calibrate, read_evidence


class TileExtractor(Extractor):
    def __init__(
        self,
        semantic,
        lower,
        associations,
        inputs=None,
        coordinates=None,
        concrete_loops=False,
        prepared=None,
    ):
        super().__init__(
            prepared.envelope if prepared else prepare_semantic(semantic, lower),
            inputs=inputs,
            coordinates=coordinates,
            concrete_loops=concrete_loops,
        )
        self.semantic_ir = semantic
        self.calibrated = bool(prepared and prepared.profile.calibration)
        self.width = self.lanes = 1
        self.extents[4] = 1
        self.implementation = (
            deepcopy(prepared.implementation) if prepared else implementation_summary(lower, associations)
        )
        self.origin = None
        self.reduction_groups = (
            prepared.reduction_groups
            if prepared
            else ReductionGroups(semantic, lower, associations, self.implementation)
        )
        self.reduction_audits = []
        self.region_origins = {}
        self.copy_sites = {}
        self.boundaries = []
        self.reducers = {}
        self.reducer_seeds = {}
        self.open_groups, self.groups = [], []
        self.layouts = {}
        self.pointwise_replicas = {}
        self.fragment_threads = {}
        self.buffer_ids = {
            ptr: identity for identity, ptr in semantic.document.get("buffer_origins", {}).items()
        }
        require(self.buffer_ids, "missing buffer origin identities")
        self.physical_views = set()
        self.register_samples = RegisterSamples(self)
        self.row_axes, self.fusion_domains = {}, {}
        self.shared_layouts = {}
        layout_evaluator = ScalarEvaluator(self.ir, INTEGER_TYPES, dtype_shape)
        require("layout_maps" in semantic.document, "missing explicit shared layout coordinate metadata")
        for identity, spec in semantic.mapping(semantic.document["layout_maps"]).items():
            pointer = semantic.document["buffer_origins"][identity]
            if prepared and pointer in prepared.shared_layouts:
                self.shared_layouts[pointer] = prepared.shared_layouts[pointer]
                continue
            fields = semantic.mapping(spec)
            variables = semantic.data(fields["variables"])
            shape = [semantic.scalar(x, {}) for x in semantic.data(fields["input_shape"])]
            require(
                len(variables) == len(shape) and prod(shape) <= 65536,
                "shared layout mapping exceeds bounded tile geometry",
            )
            types = {
                n["data"]["dtype"]
                for n in semantic.nodes
                if n["type"] == "tirx.Buffer" and n["data"]["data"] == pointer
            }
            require(len(types) == 1, "ambiguous logical shared buffer element type")
            bits = ELEMENT_BITS[next(iter(types))]
            layout_evaluator.tree(fields["offset"])
            pure_layout = layout_evaluator.variables[fields["offset"]] <= set(variables)
            byte_map = defaultdict(set)
            for logical, coordinates in enumerate(product(*(range(n) for n in shape))):
                if pure_layout:
                    # Reuse the existing typed integer AST evaluator only for
                    # proven coordinate-only expressions. Data-dependent and
                    # symbolic accesses still use the dependency-aware path.
                    offset = layout_evaluator(fields["offset"], dict(zip(variables, coordinates)))
                else:
                    env = {v: Address(i) for v, i in zip(variables, coordinates)}
                    env["__scalar_memo"] = {}
                    offset = self.constant(fields["offset"], env)
                require(offset >= 0, "negative physical layout coordinate")
                if bits % 8 == 0:
                    for byte in range(bits // 8):
                        byte_map[logical * (bits // 8) + byte].add(offset * (bits // 8) + byte)
                else:
                    for bit in range(bits):
                        byte_map[(logical * bits + bit) // 8].add((offset * bits + bit) // 8)
            self.shared_layouts[pointer] = byte_map
            if prepared:
                prepared.shared_layouts[pointer] = byte_map
        # Layout objects remain in the serialized IR and are associated by exact
        # Buffer references in layout_map. Names are only for human inspection.
        for ref, node in enumerate(self.ir.nodes):
            if node["type"] == "tirx.SBlock":
                attrs = self.ir.mapping(node["data"]["annotations"])
                if "layout_map" in attrs:
                    pairs = self.ir.data(attrs["layout_map"])
                    for buffer, layout in zip(pairs[::2], pairs[1::2]):
                        self.layouts[buffer] = layout
                if "reducer_info_v2" in attrs:
                    pairs = self.ir.data(attrs["reducer_info_v2"])
                    for ptr, info in zip(pairs[::2], pairs[1::2]):
                        self.reducers[ptr] = self.ir.data(self.ir.mapping(info)["op"])
            elif node["type"] == "tirx.Call" and self.ir.data(node["data"]["op"]) == "tl.tileop.reduce":
                args = self.ir.data(node["data"]["args"])
                _, src = self.ir.call(args[0])
                _, dst = self.ir.call(args[1])
                axis = self.ir.scalar(args[3], {})
                remaining = [i for i in range(len(src) - 2) if i != axis]
                if len(remaining) == 1:
                    self.row_axes[self.ir.data(self.ir.data(src[0])["buffer"])["data"]] = remaining[0]
                    self.row_axes[self.ir.data(self.ir.data(dst[0])["buffer"])["data"]] = 0

    def loop_trial_inputs(self):
        # These physical address maps are built before the kernel walk. Both
        # sides of a speculative loop see exactly the same logical layout.
        return (*super().loop_trial_inputs(), self.shared_layouts)

    def geometry(self, ptr, starts, width, groups=None, access_bytes=None):
        view = super().geometry(ptr, starts, width, groups, access_bytes)
        if self.scope(ptr) not in ("shared", "shared.dyn") or view in self.physical_views:
            return view
        identity = self.buffer_ids.get(ptr)
        mapping = self.implementation["buffer_mapping"].get(identity)
        require(mapping is not None, f"lost physical allocation mapping for shared buffer {identity}")
        allocation, offset = mapping["allocation"], mapping["offset"]
        physical = self.implementation["allocations"][allocation]
        self.allocations.setdefault(
            allocation, dict(storage="tsm", bytes=physical["bytes"], slots=1, lane_stride=0)
        )
        v = self.views[view]
        v["allocation"] = allocation
        if ptr in self.shared_layouts:
            from gtsim_region_memory import union

            require(
                not any(v.get("shift", ZERO)),
                "symbolic shared translation through a nonlinear layout needs a residue proof",
            )
            layout = self.shared_layouts[ptr]
            addresses = {p for a, b in v["ranges"] for logical in range(a, b) for p in layout.get(logical, ())}
            v["ranges"] = [list(pair) for pair in union((p + offset, p + offset + 1) for p in addresses)]
        else:
            # No layout_map entry means the compiler kept the declared linear
            # storage layout, not that layout metadata can be discarded.
            v["ranges"] = [[a + offset, b + offset] for a, b in v["ranges"]]
        require(
            v["ranges"][-1][1] <= physical["bytes"], "logical view exceeds mapped physical shared storage"
        )
        self.physical_views.add(view)
        return view

    def thread_env(self, env, tid, uniform=None):
        return {**super().thread_env(env, tid, uniform), "__thread_id": tid}

    def contexts(self, environments, collective=False):
        result = []
        # Uniform logical domains all use the same thread coordinates. Share
        # only immutable axis bindings, never a per-element scalar memo.
        axes = {self.axes[k]: Address(0) for k in ("threadIdx.x", "threadIdx.y", "threadIdx.z")
                if k in self.axes}
        for i, env in enumerate(environments):
            thread = env.get("__thread_id", next(iter(env.get("__thread_domain", (0,)))))
            if thread == 0:
                context = {**env, **axes, "tid": 0, "__domain": i, "__thread_id": 0, "__scalar_memo": {}}
            else:
                context = self.thread_env(env, thread)
                context.update(tid=0, __domain=i, __thread_id=thread)
            result.append(context)
        return result

    def thread_dependent(self, ref, env=None):
        threads = {v for k, v in self.axes.items() if k.startswith("threadIdx.")}
        for node in self.semantic_ir.expressions(ref):
            if node in threads:
                return True
            binding = env.get(node) if env else None
            if isinstance(binding, BoundValue) and binding.thread_offsets is not None:
                return True
            if isinstance(binding, tuple) and binding[0] == "expression":
                if self.thread_dependent(binding[1], binding[2]):
                    return True
        return False

    def execution_environments(self, ref, environments, per_thread=False):
        return [e for _, domain in self.execution_domains(ref, environments, per_thread) for e in domain]

    def execution_domains(self, ref, environments, per_thread=False):
        """Resolve a scalar statement's domain without multiplying logical tiles.

        Parallel domains already enumerate semantic elements. Scalar per-thread
        intrinsics instead use the launch domain restricted by enclosing masks.
        Collective tile operations never enter this path.
        """
        static_dependent = self.thread_dependent(ref)
        for env in environments:
            dependent = static_dependent or (env.get("__thread_values") and self.thread_dependent(ref, env))
            if "__thread_id" in env or env.get("__logical_domain"):
                require(
                    not (env.get("__logical_domain") and dependent and "__thread_id" not in env),
                    "mixed logical/thread domain requires an explicit participant mapping",
                )
                yield env, [env]
            elif per_thread or "__thread_domain" in env or dependent:
                yield (
                    env,
                    [{**env, "__thread_id": t} for t in env.get("__thread_domain", range(self.threads))],
                )
            else:
                yield env, [env]

    def bind_value(self, ref, var, value, env):
        self.bind_domain(ref, var, value, [env])

    def bind_domain(self, ref, var, value, environments):
        # Validate before aliasing or deferring a value: a temporary must not
        # erase the participant mapping required by its inline expression.
        domains = []
        for env, domain in self.execution_domains(value, environments):
            if self.thread_dependent(value, env):
                env["__thread_values"] = True
            else:
                # A thread-invariant lexical value is one broadcast value,
                # including inside a masked region. Do not turn it into a
                # thread-indexed binding merely because a mask is in scope.
                domain = [env]
            domains.append((env, domain))
        if self.ir.kind(value) == "tirx.Var" and all(
            isinstance(env.get(value), BoundValue) for env in environments
        ):
            for env in environments:
                env[var] = env[value]
            return
        if not any(self.has_value_storage(value, env) for env in environments):
            for env in environments:
                env[var] = ("expression", value, dict(env))
            return
        self.bind_samples(ref, var, value, [e for _, domain in domains for e in domain])
        for env, domain in domains:
            if domain[0] is env:
                continue
            # A lexical value spanning physical participants retains all slots
            # so nested masks can select the corresponding producer's storage.
            sample = domain[0][var]
            env[var] = BoundValue(
                sample.allocation,
                sample.bytes_per_thread,
                {(e["__thread_id"], lane): v for e in domain for (_, lane), v in e[var].values.items()},
                thread_offsets={e["__thread_id"]: e[var].offset for e in domain},
            )
            env["__thread_values"] = True

    def bind_samples(self, ref, var, value, environments):
        """Materialize one logical vector value, retaining each element's slot."""
        self.address_reads = set()
        self.select_controls(environments)
        contexts = self.contexts(environments)
        dtype, width = dtype_shape(self.ir.data(var)["dtype"])
        size = (ELEMENT_BITS[dtype] * width + 7) // 8
        name = "binding" + str(len(self.allocations))
        self.allocations[name] = dict(storage="register", bytes=size * len(contexts), slots=1, lane_stride=0)
        bindings = [BoundValue(name, size, {}, offset=i * size) for i in range(len(contexts))]
        operations, reads = [], set()
        deps = self.value_expression(value, contexts, operations, reads)
        if not deps:
            self.add_operation(operations, "vector", op="move", dtype=dtype, elements=len(contexts) * width)
        if dtype in INTEGER_TYPES or dtype == "bool":
            for bound, context in zip(bindings, contexts):
                for lane in range(width):
                    try:
                        bound.values[0, lane] = self.scalar(value, {**context, "vector_index": lane})
                    except SpecializationRequired as error:
                        bound.values[0, lane] = error
                    except (ValueError, KeyError):
                        pass
        self.emit(ref, operations, reads | self.address_reads, set(self.bound_views(zip(bindings, contexts))))
        for env, bound in zip(environments, bindings):
            env[var] = bound

    def add_operation(self, operations, kind, depends=(), **work):
        if kind == "vector":
            work["grain_mode"] = "logical"
        return super().add_operation(operations, kind, depends, **work)

    def memory_operation(
        self,
        operations,
        view,
        write=False,
        depends=(),
        atomic=False,
        request_bytes=None,
        executed_bytes=None,
        path=None,
    ):
        # A logical parallel domain owns an effective-byte union. Per-thread
        # scalar load widths would charge packed FP4 bytes twice and broadcast
        # operands once per logical consumer. Neither is a tile byte footprint.
        return super().memory_operation(
            operations, view, write, depends, atomic, request_bytes=1, executed_bytes=None, path=path
        )

    def allocate(self, ref, env):
        b = self.ir.data(ref)
        ptr = b["data"]
        if ptr in self.local_sizes:
            return
        dtype, lanes = dtype_shape(b["dtype"])
        size = (
            prod(self.constant(x, env) for x in self.ir.data(b["shape"])) * ELEMENT_BITS[dtype] * lanes + 7
        ) // 8
        scope = self.scope(ptr)
        require(scope in ("local", "shared", "shared.dyn"), f"unsupported logical buffer scope {scope}")
        self.local_sizes[ptr] = size
        self.allocations["buffer" + str(ptr)] = dict(
            storage="register" if scope == "local" else "tsm", bytes=size, slots=1, lane_stride=0
        )

    def emit(self, ref, operations, reads, writes, **kwargs):
        if not operations:
            operations = [dict(id="empty", kind="delay", cycles=0, source="semantic ordering only")]
        name = super().emit(ref, operations, reads, writes, **kwargs)
        if name != "capture":
            self.region_origins[name] = self.origin
            self.templates[-1]["evidence"] = (
                f"semantic origin {self.origin}; logical tile domain, physical supplement by compiler-carried ID"
            )
        return name

    def tile_view(self, ref, env, slice_axis=None, slice_index=None, window=None):
        op, args = self.ir.call(ref)
        require(op == "tl.region", "tile operand must be an explicit region")
        load = self.ir.data(args[0], "tirx.BufferLoad")
        b = self.ir.data(load["buffer"])
        ptr = b["data"]
        shape = [self.constant(x, env) for x in self.ir.data(b["shape"])]
        strides = [self.constant(x, env) for x in self.ir.data(b["strides"])] or [
            prod(shape[i + 1 :]) for i in range(len(shape))
        ]
        extent = [self.constant(x, env) for x in args[2:]]
        require(len(shape) == len(extent) and all(x > 0 for x in extent), "invalid tile region rank/extents")
        start = [self.scalar(x, env) for x in self.ir.data(load["indices"])]
        original_extent = list(extent)
        if window is not None:
            require(len(window) == len(extent), "copy window rank mismatch")
            for i, (lo, size) in enumerate(window):
                start[i] = start[i].plus(Address(lo))
                extent[i] = size
        if slice_axis is not None:
            start[slice_axis] = start[slice_axis].plus(Address(slice_index))
            extent[slice_axis] = 1
        for value, count, bound in zip(start, extent, shape):
            lo, hi = self.bounds(value)
            require(
                0 <= lo and hi + count <= bound,
                "tile region outside declared shape (masked tiles need an explicit partition)",
            )
        bits = ELEMENT_BITS[b["dtype"]]
        base = Address(self.constant(b["elem_offset"], env))
        for index, stride in zip(start, strides):
            base = base.plus(index.scale(stride))
        # Coalesce the maximal physically contiguous suffix. Rectangles retain
        # holes/strides, rather than charging their bounding box as useful bytes.
        count, axis = 1, len(shape) - 1
        while axis >= 0 and strides[axis] == count:
            count *= extent[axis]
            axis -= 1
        require(count * bits % 8 == 0, "sub-byte tile region needs packed-byte ownership proof")
        starts = []
        require(prod(extent[: axis + 1]) <= 65536, "tile rectangle decomposition exceeds analysis bound")
        for indices in product(*(range(n) for n in extent[: axis + 1])):
            value = base.plus(Address(sum(i * s for i, s in zip(indices, strides)))).scale(bits)
            require(
                value.base % 8 == 0 and all(s % 8 == 0 for s in value.shift), "unaligned packed tile view"
            )
            starts.append(Address(value.base // 8, tuple(s // 8 for s in value.shift)))
        view = self.geometry(ptr, starts, count * bits // 8)
        self.access_widths[view] = count * bits // 8
        return view, b["dtype"], prod(extent), original_extent

    def copy_window(self, ref, env):
        _, args = self.ir.call(ref)
        load = self.ir.data(args[0], "tirx.BufferLoad")
        buffer = self.ir.data(load["buffer"])
        extents = [self.constant(x, env) for x in args[2:]]
        shape = [self.constant(x, env) for x in self.ir.data(buffer["shape"])]
        result = []
        for index, size, bound in zip(self.ir.data(load["indices"]), extents, shape):
            start = self.scalar(index, env)
            low, high = self.bounds(start)
            if low >= 0 and high + size <= bound:
                result.append((0, size))
            else:
                require(self.scope(buffer["data"]) == "global", "out-of-bounds internal tile copy")
                if start.shift != ZERO:
                    raise SpecializationRequired(
                        "masked copy extent varies across launch/loop domain", (start,)
                    )
                begin, end = max(0, -start.base), min(size, bound - start.base)
                result.append((begin, max(0, end - begin)))
        return extents, result, buffer["dtype"]

    def copy_operations(self, args, env, operations, reads, writes, path):
        src_shape, src_valid, dtype = self.copy_window(args[0], env)
        dst_shape, dst_valid, out = self.copy_window(args[1], env)
        require(prod(src_shape) == prod(dst_shape), "copy logical element counts differ")
        source = [v for n, v in zip(src_shape, src_valid) if n != 1]
        target = [v for n, v in zip(dst_shape, dst_valid) if n != 1]
        if [n for n in src_shape if n != 1] != [n for n in dst_shape if n != 1]:
            require(
                src_valid == [(0, n) for n in src_shape] and dst_valid == [(0, n) for n in dst_shape],
                "masked reshape copy needs an explicit logical mapping",
            )
            src_window, count = src_valid, prod(src_shape)
        else:
            common = [
                (max(a, c), max(0, min(a + b, c + d) - max(a, c))) for (a, b), (c, d) in zip(source, target)
            ]
            count = prod(n for _, n in common)
            coordinates = iter(common)
            src_window = [(0, 1) if n == 1 else next(coordinates) for n in src_shape]
        if not prod(n for _, n in src_valid):
            count = 0
        dest_count = prod(n for _, n in dst_valid)
        if not dest_count:
            return
        dst = self.tile_view(args[1], env, window=dst_valid)[0]
        deps = []
        if count:
            src = self.tile_view(args[0], env, window=src_window)[0]
            deps = self.traffic(operations, src, path=path)
            reads.add(src)
            if dtype != out:
                deps = [
                    self.add_operation(
                        operations,
                        "vector",
                        deps,
                        op="cast_bf16" if out == "bfloat16" and dtype == "float32" else "cast",
                        dtype=dtype,
                        output_dtype=out,
                        elements=count,
                    )
                ]
            elif (
                self.allocations[self.views[src]["allocation"]]["storage"]
                == self.allocations[self.views[dst]["allocation"]]["storage"]
                == "register"
            ):
                deps = [
                    self.add_operation(operations, "vector", deps, op="move", dtype=dtype, elements=count)
                ]
        if dest_count > count:
            deps.append(
                self.add_operation(operations, "vector", op="fill", dtype=out, elements=dest_count - count)
            )
        self.traffic(operations, dst, True, deps)
        writes.add(dst)

    def access_ptr(self, ref, env, mode):
        name, args = self.ir.call(ref)
        if name != "tl.access_ptr":
            return super().access_ptr(ref, env, mode)
        require(len(args) == 3 and self.constant(args[2], env) == mode, "invalid semantic access pointer")
        access = self.ir.data(args[0], "tirx.BufferLoad")
        view, dtype, width = self.buffer_access(access, [env])
        require(
            width == 1 and self.scope(self.ir.data(access["buffer"])["data"]) == "global",
            "semantic scalar intrinsic pointer must identify global storage",
        )
        v = self.views[view]
        require(len(v["ranges"]) == 1, "non-contiguous scalar pointer")
        return (
            self.ir.data(access["buffer"])["data"],
            Address(v["ranges"][0][0], tuple(v["shift"])),
            self.constant(args[1], env),
            dtype,
        )

    def traffic(self, operations, view, write=False, depends=(), path=None):
        node = self.memory_operation(operations, view, write, depends, request_bytes=1, path=path)
        return [node] if node else list(depends)

    def details(self):
        require(
            self.origin in self.implementation["operations"], f"missing physical evidence for {self.origin}"
        )
        return self.implementation["operations"][self.origin]

    def parallel_body(self, ref, environments):
        """Interpret structured logical domains, batching each statement's work.

        Serial loops retain iteration order; parallel axes only expand coordinate
        contexts, never hardware threads or scheduling nodes. Statement regions
        use the same range dependency tracker as ordinary tile operations.
        """
        if not environments:
            return
        ir = self.ir
        kind, data = ir.kind(ref), ir.data(ref)
        if kind == "tirx.For":
            require(
                not data.get("thread_binding") and data["kind"] in (0, 1, 3),
                "unsupported logical domain loop",
            )
            spans = [(self.constant(data["min"], e), self.constant(data["extent"], e)) for e in environments]
            require(sum(n for _, n in spans) <= 65536, "logical element geometry exceeds analysis bound")
            if data["kind"] == 1:
                nested = [
                    {**env, data["loop_var"]: Address(i), "__logical_domain": True}
                    for env, (lo, n) in zip(environments, spans)
                    for i in range(lo, lo + n)
                ]
                self.parallel_body(data["body"], nested)
            else:
                for step in range(max(n for _, n in spans)):
                    nested = [
                        {**env, data["loop_var"]: Address(lo + step)}
                        for env, (lo, n) in zip(environments, spans)
                        if step < n
                    ]
                    self.parallel_body(data["body"], nested)
        elif kind == "tirx.SeqStmt":
            for child in ir.data(data["seq"]):
                self.parallel_body(child, environments)
        elif kind == "tirx.AttrStmt" and ir.data(data["attr_key"]) == "gtsim.origin":
            previous = self.origin
            self.origin = ir.scalar(data["node"], {})
            self.parallel_body(data["body"], environments)
            self.origin = previous
        elif kind == "tirx.IfThenElse":
            branches = self.condition_domains(ref, data["condition"], environments)
            for child, truth in ((data["then_case"], True), (data.get("else_case"), False)):
                if child:
                    self.parallel_body(child, branches[truth])
        elif kind == "tirx.Bind":
            self.bind_domain(ref, data["var"], data["value"], environments)
        elif kind == "tirx.BufferStore":
            self.pointwise(ref, self.execution_environments(ref, environments))
        elif kind == "tirx.Evaluate":
            value = ir.data(ref)["value"]
            if ir.kind(value) == "tirx.Call" and ir.call(value)[0] == "tl.reducer_update":
                self.reducer_update(ref, environments)
            else:
                self.intrinsic(ref, environments)
        else:
            self.fail(ref, "unsupported structured logical parallel statement")

    def pointwise_sample(self, ref, environments):
        return self.sample_contexts(ref, environments, self.contexts(environments))

    def sample_contexts(self, ref, environments, contexts):
        d = self.ir.data(ref)
        self.address_reads = set()
        self.select_controls(environments)
        key = self.register_samples.key(ref, contexts)
        cached = self.register_samples.get(key)
        if cached is not None:
            self.expression_writes, self.expression_barrier = set(), False
            return cached
        if len(contexts) > 1:
            index_views = {}
            for context in contexts:
                context["__index_views"] = index_views
        operations, reads = [], set()
        dest, dtype, width = self.buffer_access(d, contexts)
        deps = self.value_expression(d["value"], contexts, operations, reads)
        if not deps:
            deps = [
                self.add_operation(
                    operations,
                    "vector",
                    op="move" if reads else "fill",
                    dtype=dtype,
                    elements=len(contexts) * width,
                )
            ]
        self.traffic(operations, dest, True, deps)
        # A logical parallel store to a distributed register fragment may execute
        # on several lanes per element. Charge arithmetic only; views and copy
        # bytes still describe the original addresses.
        if environments[0].get("__logical_domain") and "__thread_id" not in environments[0]:
            if ref not in self.pointwise_replicas:
                layout = self.layouts.get(d["buffer"])
                copies = 1
                if layout is not None and self.ir.kind(layout) == "tl.Fragment":
                    copies = self.ir.scalar(self.ir.data(layout)["replicate_size"], {})
                self.pointwise_replicas[ref] = copies
            copies = self.pointwise_replicas[ref]
            if copies > 1:
                # A partitioned CTA can still include every physical owner of
                # the fragment. Prove coverage before charging all replicas.
                domains = {e["__thread_domain"] for e in environments if "__thread_domain" in e
                           and len(e["__thread_domain"]) != self.threads}
                if domains:
                    layout = self.layouts[d["buffer"]]
                    if layout not in self.fragment_threads:
                        slots = fragment_slots(self.semantic_ir, layout)
                        self.fragment_threads[layout] = {thread for thread, _ in slots}
                    owners = self.fragment_threads[layout]
                    require(owners and all(owners.issubset(domain) for domain in domains),
                            "thread mask excludes fragment replica owners")
                for operation in operations:
                    if operation["kind"] == "vector":
                        operation["replicas"] = copies
        sample = dict(operations=operations, reads=sorted(reads | self.address_reads), writes=[dest])
        self.register_samples.put(key, sample)
        return sample

    def value_expression(self, ref, contexts, operations, reads):
        """Charge a pure value over its semantic evaluation domain.

        Fill/init has one scalar context, independent of destination tile size;
        pointwise/update has its logical element contexts. The common evaluator
        supplies loads, arithmetic, casts, bound values and internal dependencies.
        Explicit Let-bound values are reused; separate expression occurrences
        remain separate evaluations (no speculative cross-operation CSE).
        """
        self.expression_writes, self.expression_barrier = set(), False
        try:
            deps = self.expression(ref, contexts, operations, reads)
            require(
                not self.expression_writes and not self.expression_barrier,
                "value parameter has storage/synchronization side effects",
            )
            return deps
        except SpecializationRequired:
            raise  # Preserve the domain so the common family planner can split it.
        except ValueError as error:
            self.fail(ref, f"semantic origin {self.origin}: unsupported value parameter: {error}")

    def pointwise(self, ref, environments, partitioned=False):
        store = self.ir.data(ref)
        dtype = dtype_shape(self.ir.data(store["buffer"])["dtype"])[0]
        if dtype in INTEGER_TYPES or dtype == "bool":
            # Share ordered value-state handling with the original direct tile
            # evaluator: predicates/indices must observe the incoming state.
            return super().emit_store(ref, environments)
        dest = self.ir.data(store["buffer"])["data"]
        # Row partitioning exists to expose streamed pointwise/reduction
        # overlap. A domain smaller than one streaming group cannot benefit;
        # keep its independent elements together as one logical vector tile.
        if dest in self.row_axes and not partitioned and len(environments) >= 256:
            index = self.ir.data(store["indices"])[self.row_axes[dest]]
            groups = defaultdict(list)
            for env in environments:
                groups[self.constant(index, env)].append(env)
            for row, group in groups.items():
                before = len(self.templates)
                self.pointwise(ref, group, True)
                for template in self.templates[before:]:
                    self.fusion_domains[template["id"]] = (dest, row)
            return
        partition = len(environments) >= 256 and len(environments) % 128 == 0
        if partition:
            contexts = self.contexts(environments)
            sample = self.sample_contexts(ref, environments, contexts)
            # Address evaluation can emit local/control dependencies. In
            # that case every chunk must rediscover its own producers.
            replay_addresses = bool(self.address_reads)
        else:
            sample = self.pointwise_sample(ref, environments)
        name = self.emit(ref, sample["operations"], set(sample["reads"]), set(sample["writes"]))
        # Distinct per-element indices, not a kernel name, prove pointwise
        # in-place updates. Cross-index recurrences keep their completion edge.
        indices = self.ir.data(store["indices"])
        indexed_reads = []
        from gtsim_tile_bundle import IR

        ir = IR.__new__(IR)
        ir.nodes = self.ir.nodes
        for expr in ir.expressions(store["value"]):
            if ir.kind(expr) == "tirx.BufferLoad":
                data = ir.data(expr)
                if ir.data(data["buffer"])["data"] == dest:
                    indexed_reads.append(ir.data(data["indices"]))
        equal = all(
            len(read) == len(indices)
            and all(
                a == b or self.scalar(a, env) == self.scalar(b, env)
                for env in environments
                for a, b in zip(read, indices)
            )
            for read in indexed_reads
        )
        if equal and name != "capture" and self.calibrated and all(
            op["kind"] == "vector" for op in sample["operations"]
        ):
            self.templates[-1]["dependency_scope"] = "elementwise"
        if not equal:
            self.control_regions.add(name)
            self.boundaries.append(
                dict(
                    region=name,
                    category="algorithm",
                    reason="cross-index read/write dependence; no pointwise streaming proof",
                )
            )
        elif partition:
            chunks = []
            for i in range(0, len(environments), 128):
                subset = contexts[i:i + 128]
                domain = environments[i:i + 128]
                if any("uniform" in ctx for ctx in subset):
                    # A thread may reference its warp leader's scalar memo.
                    # Keep that pair private to the new evaluation.
                    chunks.append(self.pointwise_sample(ref, domain))
                    continue
                for j, ctx in enumerate(subset):
                    ctx["__domain"] = j
                    if replay_addresses:
                        ctx["__scalar_memo"].clear()
                chunks.append(self.sample_contexts(ref, domain, subset))
            self.stream_candidates[name] = chunks

    def reduction(self, ref, args, env):
        source, dtype, count, shape = self.tile_view(args[0], env)
        destination, out, outputs, _ = self.tile_view(args[1], env)
        mode = self.ir.scalar(args[2], {})
        axis = self.constant(args[3], env)
        require(
            mode in ("sum", "max", "min", "absmax", "abssum") and 0 <= axis < len(shape),
            "unsupported reduction operator/axis",
        )
        require(count // shape[axis] == outputs, "reduction shape mismatch")
        clear = self.constant(args[4], env)
        require(clear in (0, 1), "invalid reduction clear flag")
        physical = self.details()["reduction"]
        if physical is None and self.details()["local_arithmetic"]:
            physical = {"stages": []}  # Proven local-only lowered reduction: no communication to supplement.
        require(physical is not None, "reduction missing lower communication evidence")
        # Keep logical rows and arithmetic separate, joining their completion
        # only when device call/warp evidence proves shared communication.
        # Workspace WAW edges retain physical lifetime reuse between groups.
        row_axes = [i for i in range(len(shape)) if i != axis]
        require(len(row_axes) <= 1, "multi-axis output reduction partition not yet proved")
        output_buffer = self.ir.data(self.ir.call(args[1])[1][0])["buffer"]
        groups = (
            self.reduction_groups.groups(self.origin, output_buffer)
            if physical.get("span") or physical.get("stages")
            else []
        )
        if not groups:
            groups = [dict(outputs=[row], calls=[]) for row in range(outputs)]
        require(
            sorted(row for g in groups for row in g["outputs"]) == list(range(outputs)),
            f"{self.origin}: reduction execution groups do not cover the logical output domain",
        )
        for group in groups:
            operations, reads, writes, arithmetic = [], set(), set(), []
            for row in group["outputs"]:
                src = self.tile_view(args[0], env, row_axes[0], row)[0] if row_axes else source
                dst = self.tile_view(args[1], env, 0, row)[0] if row_axes else destination
                deps = self.traffic(operations, src)
                reads.add(src)
                writes.add(dst)
                if dtype != out:
                    deps = [
                        self.add_operation(
                            operations,
                            "vector",
                            deps,
                            op="cast",
                            dtype=dtype,
                            output_dtype=out,
                            elements=shape[axis],
                        )
                    ]
                if mode.startswith("abs"):
                    deps = [
                        self.add_operation(
                            operations, "vector", deps, op="abs", dtype=out, elements=shape[axis]
                        )
                    ]
                combine = {"sum": "add", "abssum": "add", "max": "max", "absmax": "max", "min": "min"}[mode]
                if shape[axis] > 1:
                    deps = [
                        self.add_operation(
                            operations, "vector", deps, op=combine, dtype=out, elements=shape[axis] - 1
                        )
                    ]
                arithmetic.extend(deps)
            deps = self.group_communication(operations, group["calls"], arithmetic)
            for dst in sorted(writes):
                final = list(deps)
                if not clear:
                    reads.add(dst)
                    final += self.traffic(operations, dst)
                    final = [
                        self.add_operation(operations, "vector", final, op=combine, dtype=out, elements=1)
                    ]
                self.traffic(operations, dst, True, final)
            self.emit_reduction(ref, operations, reads, writes, dict(stages=group["calls"]))
            self.reduction_audits.append(dict(origin=self.origin, region=self.templates[-1]["id"], **group))

    def group_communication(self, operations, calls, depends):
        """One service per actual call/iteration/warp; no per-output rounding."""
        deps = list(dict.fromkeys(depends))
        batches = {}
        for call in calls:
            key = (call["call"], call["node"], tuple(tuple(x) for x in call["instance"]))
            if key not in batches:
                batches[key] = dict(call, threads=[])
            batches[key]["threads"].extend(call["threads"])
        for call in batches.values():
            participants = call["threads"]
            warps = defaultdict(int)
            for thread in participants:
                warps[thread // 32] += 1
            distance = call["span"] // 2
            while distance >= call["stride"]:
                if distance >= 32:
                    require("allocation" in call, "missing cross-warp workspace")
                    size = len(participants) * ELEMENT_BITS[call["dtype"]] // 8
                    before = self.add_operation(
                        operations, "delay", deps, cycles=0, source="AllReduce shared-stage pre-store barrier"
                    )
                    store = self.add_operation(operations, "port", [before], port="TSM", bytes=size)
                    ready = self.add_operation(
                        operations,
                        "delay",
                        [store],
                        cycles=0,
                        source="AllReduce shared-stage post-store barrier",
                    )
                    deps = [self.add_operation(operations, "port", [ready], port="TSM", bytes=size)]
                else:
                    words = (ELEMENT_BITS[call["dtype"]] + 31) // 32
                    for _ in range(words):
                        deps = [
                            self.add_operation(
                                operations,
                                "vector",
                                deps,
                                op="shuffle_xor",
                                dtype="float32",
                                elements=len(participants),
                                rounding_groups=list(warps.values()),
                            )
                        ]
                distance //= 2
        return deps

    def emit_reduction(self, ref, operations, reads, writes, physical):
        workspaces = [stage for stage in physical.get("stages", [physical]) if "allocation" in stage]
        for stage in workspaces:
            workspace = stage["allocation"]
            allocation = self.implementation["allocations"][workspace]
            self.allocations.setdefault(
                workspace, dict(storage="tsm", bytes=allocation["bytes"], slots=1, lane_stride=0)
            )
            lo, hi = stage["range"]
            view = f"{workspace}:{lo}:{hi}"
            self.views[view] = dict(
                allocation=workspace, offset=0, shape=[hi - lo], dtype="uint8", ranges=[[lo, hi]]
            )
            # Workspace contents have no incoming value: the operation writes
            # its own partials before reading them. WAW encodes lifetime reuse.
            writes = writes | {view}
        name = self.emit(ref, operations, reads, writes)
        self.control_regions.add(name)
        self.boundaries.append(
            dict(
                region=name,
                category="algorithm",
                reason="reduction output waits for its full semantic reduction axis",
            )
        )
        for stage in workspaces:
            self.boundaries.append(
                dict(
                    region=name,
                    category="physical_reuse",
                    reason=f"lowered workspace {stage['allocation']} {stage['range']}; reused across output rows/operations",
                )
            )

    def intrinsic(self, ref, environments):
        self.address_reads = set()
        self.select_controls(environments)
        env = environments[0]
        ir = self.ir
        value = ir.data(ref)["value"]
        if ir.kind(value) in ("ir.IntImm", "ir.FloatImm"):
            return
        name, args = ir.call(value)
        if name == "tl.atomic_add_elem_op":
            return super().intrinsic(ref, self.execution_environments(value, environments, per_thread=True))
        require(len(environments) == 1, "tile intrinsic needs one tile domain")
        indices = []
        for arg in args:
            if ir.kind(arg) == "tirx.Call" and ir.call(arg)[0] == "tl.region":
                load = ir.data(ir.call(arg)[1][0], "tirx.BufferLoad")
                indices.extend(ir.data(load["indices"]))
        env = self.value_control(ref, indices, env)
        ops, reads, writes = [], set(), set()
        matrix_pipeline = None
        copy_site = None
        if name == "tl.tileop.copy":
            require(len(args) == 2, f"semantic origin {self.origin}: unsupported copy parameters")
            detail = self.details()
            asynchronous = detail["aiu"] or detail["other_async"]
            buffers = [ir.data(ir.data(ir.call(arg)[1][0])["buffer"]) for arg in args]
            src_scope, dst_scope = [self.scope(b["data"]) for b in buffers]
            if src_scope == "global" and dst_scope.startswith("shared"):
                kinds = detail["copy_kinds"]
                require(len(kinds) == 1, f"{self.origin}: ambiguous or missing global-to-TSM data flow")
                copy_site = dict(origin=self.origin, kind=kinds[0], semantic_node=ref,
                                 device_nodes=detail["device_nodes"], vector_bits=detail["vector_bits"],
                                 dtype=buffers[0]["dtype"])
            self.copy_operations(args, env, ops, reads, writes, "l2" if asynchronous else "kvd")
        elif name == "tl.tileop.atomicadd":
            require(len(args) == 2, "unsupported atomic tile parameters")
            src, dtype, count, _ = self.tile_view(args[0], env)
            dst, out, n, _ = self.tile_view(args[1], env)
            require(dtype == out == "float32" and n == count, "unsupported atomic tile shape/type")
            require(
                self.allocations[self.views[dst]["allocation"]]["storage"] == "global",
                "atomic tile destination must be global",
            )
            deps = self.traffic(ops, src)
            self.memory_operation(ops, dst, True, deps, atomic=True, path="l2")
            reads.add(src)
            writes.add(dst)
        elif name == "tl.tileop.fill" or name == "tl.tileop.reducer_init":
            require(
                len(args) in ((1, 2) if name == "tl.tileop.reducer_init" else (2,)),
                f"semantic origin {self.origin}: unexpected {name} parameters",
            )
            dst, dtype, count, _ = self.tile_view(args[0], env)
            deps = []  # Omitted reducer seed is its constant identity.
            if len(args) == 2:
                value_type, width = dtype_shape(ir.data(args[1])["dtype"])
                require(width == 1, f"semantic origin {self.origin}: initialization needs a scalar value")
                deps = self.value_expression(args[1], self.contexts([env]), ops, reads)
                if value_type != dtype and ir.kind(args[1]) not in ("ir.IntImm", "ir.FloatImm"):
                    deps = [
                        self.add_operation(
                            ops, "vector", deps, op="cast", dtype=value_type, output_dtype=dtype, elements=1
                        )
                    ]
            op = self.add_operation(ops, "vector", deps, op="fill", dtype=dtype, elements=count)
            self.traffic(ops, dst, True, [op])
            writes.add(dst)
            if name == "tl.tileop.reducer_init":
                _, region_args = ir.call(args[0])
                ptr = ir.data(ir.data(region_args[0])["buffer"])["data"]
                require(
                    ptr in self.reducers and ptr not in self.reducer_seeds,
                    f"semantic origin {self.origin}: invalid/reopened reducer epoch",
                )
                require(
                    self.reducers[ptr] in ("sum", "max", "min"),
                    f"semantic origin {self.origin}: unsupported reducer operation {self.reducers[ptr]}",
                )
                self.reducer_seeds[ptr] = len(args) == 2
        elif name == "tl.tileop.gemm":
            require(len(args) == 13, f"semantic origin {self.origin}: unsupported GEMM operand protocol")
            # The remaining dense-GEMM slots are static geometry/policy, not
            # silently ignored value expressions. Barrier/scaled protocols need
            # separate semantics and must not lose their source dependencies.
            controls = [self.constant(x, env) for x in args[3:]]
            require(controls[7] == 0, f"semantic origin {self.origin}: GEMM barrier operand unsupported")
            a, dtype, acount, ashape = self.tile_view(args[0], env)
            b, dtype_b, bcount, bshape = self.tile_view(args[1], env)
            c, out, ccount, cshape = self.tile_view(args[2], env)
            require(
                self.allocations[self.views[c]["allocation"]]["storage"] == "register",
                f"semantic origin {self.origin}: non-register GEMM accumulator needs a traffic mapping",
            )
            ta, tb, m, n, k = controls[:5]
            require(ta in (0, 1) and tb in (0, 1) and controls[6] in (0, 1), "invalid GEMM flags")
            require(
                acount == m * k
                and bcount == k * n
                and ccount == m * n
                and ashape[-2:] == ([k, m] if ta else [m, k])
                and bshape[-2:] == ([n, k] if tb else [k, n])
                and cshape[-2:] == [m, n],
                f"semantic origin {self.origin}: GEMM shapes/geometry mismatch",
            )
            require(dtype == dtype_b, "mixed operand GEMM type needs explicit conversion")
            require(
                self.details()["matrix_types"] == [dtype],
                "semantic/lower GEMM dtype mismatch; extra lowering conversion needs an explicit replacement rule",
            )
            schedule = self.details().get("matrix_pipeline")
            if schedule is not None:
                matrix_pipeline = resource_pipeline(schedule, m, n, k, dtype, out)
                ops = matrix_pipeline["operations"]
            else:
                deps = self.traffic(ops, a) + self.traffic(ops, b)
                self.add_operation(ops, "cube", deps, dtype=dtype, output_dtype=out, mnk=[m, n, k])
            reads.update([a, b])
            if not self.constant(args[9], env):
                reads.add(c)
            writes.add(c)
        elif name == "tl.tileop.reduce":
            require(len(args) == 5, f"semantic origin {self.origin}: unsupported reduction parameters")
            self.reduction(ref, args, env)
            return
        elif name == "tl.tileop.finalize_reducer_v2":
            require(len(args) == 2, f"semantic origin {self.origin}: unsupported finalize parameters")
            src, dtype, count, _ = self.tile_view(args[0], env)
            dst, out, n, _ = self.tile_view(args[1], env)
            require(dtype == out and n == count, "reducer finalize shape mismatch")
            physical = self.details()["reduction"]
            require(physical is not None, "reducer finalization requires communication evidence")
            output_buffer = ir.data(ir.call(args[1])[1][0])["buffer"]
            groups = self.reduction_groups.groups(self.origin, output_buffer)
            require(
                sorted(row for group in groups for row in group["outputs"]) == list(range(count)),
                f"{self.origin}: finalize execution groups do not cover output domain",
            )
            calls = [call for group in groups for call in group["calls"]]
            calls.sort(key=lambda call: (call["order"], call["threads"][0]))
            deps = self.group_communication(ops, calls, [])
            _, region_args = ir.call(args[0])
            ptr = ir.data(ir.data(region_args[0])["buffer"])["data"]
            require(ptr in self.reducer_seeds, f"semantic origin {self.origin}: finalize without init")
            if self.reducer_seeds.pop(ptr):
                # Compiler API: seed is captured at init and combined once per
                # logical output, after reducing physical partials. Never per
                # update, chunk, or replicated participant.
                deps = [
                    self.add_operation(
                        ops,
                        "vector",
                        deps,
                        op={"sum": "add", "max": "max", "min": "min"}[self.reducers[ptr]],
                        dtype=dtype,
                        elements=count,
                    )
                ]
            moved = self.add_operation(ops, "vector", deps, op="move", dtype=dtype, elements=count)
            self.traffic(ops, dst, True, [moved])
            self.emit_reduction(ref, ops, {src}, {dst}, physical)
            self.reduction_audits.extend(
                dict(origin=self.origin, region=self.templates[-1]["id"], **g) for g in groups
            )
            return
        elif name in ("tirx.ptx_commit_group", "tirx.ptx_wait_group"):
            self.async_control(ref, name, [self.constant(arg, env) for arg in args])
            return
        else:
            self.fail(ref, "unsupported semantic tile operation " + name)
        emitted = self.emit(ref, ops, reads, writes)
        if matrix_pipeline is not None:
            require(emitted != "capture", "matrix resource pipeline cannot be captured as pointwise work")
            self.templates[-1].update(matrix_pipeline)
        elif name == "tl.tileop.gemm":
            self.boundaries.append(dict(region=emitted, category="matrix",
                reason="conservative whole-tile boundary: " + str(self.details().get("matrix_boundary"))))
        if copy_site and emitted != "capture":
            copy_site["zero_fill_elements"] = sum(op["elements"] for op in ops if op.get("op") == "fill")
            self.copy_sites[emitted] = copy_site
        if name == "tl.tileop.copy" and (self.details()["aiu"] or self.details()["other_async"]):
            if self.in_parameter_loop:
                raise SpecializationRequired("tile async groups require concrete loop state", axes=(3,))
            self.open_groups.append(emitted)
            # CTA synchronization joins synchronous work, not the completion
            # of every outstanding async copy. Its explicit wait still owns
            # that completion dependency.
            self.async_regions.add(emitted)

    def async_control(self, ref, name, args):
        if name == "tirx.ptx_commit_group":
            require(not args, "unexpected async commit arguments")
            if self.open_groups:
                self.groups.append(self.open_groups)
                self.open_groups = []
            return
        require(len(args) == 1 and args[0] >= 0, "invalid async wait count")
        cutoff = max(0, len(self.groups) - args[0])
        parents = [r for group in self.groups[:cutoff] for r in group]
        del self.groups[:cutoff]
        if parents:
            self.fence = self.emit(ref, [], set(), set(), extra=parents)

    def reducer_update(self, ref, environments):
        environments = self.execution_environments(ref, environments)
        self.address_reads = set()
        self.select_controls(environments)
        ir = self.ir
        name, args = ir.call(ir.data(ref)["value"])
        require(name == "tl.reducer_update", "unsupported parallel intrinsic " + name)
        require(len(args) == 2, f"semantic origin {self.origin}: unsupported reducer update parameters")
        destination = ir.data(args[0], "tirx.BufferLoad")
        ptr = ir.data(destination["buffer"])["data"]
        require(ptr in self.reducers, "reducer update missing epoch operator metadata")
        contexts = self.contexts(environments)
        dst, dtype, _ = self.buffer_access(destination, contexts)
        ops, reads = [], {dst}
        deps = self.value_expression(args[1], contexts, ops, reads)
        self.add_operation(
            ops,
            "vector",
            deps,
            op={"sum": "add", "max": "max", "min": "min"}[self.reducers[ptr]],
            dtype=dtype,
            elements=len(contexts),
        )
        region = self.emit(ref, ops, reads, {dst})
        self.control_regions.add(region)
        self.boundaries.append(
            dict(
                region=region,
                category="algorithm",
                reason="reducer epoch update; finalize consumes all loop contributions",
            )
        )

    def condition_domains(self, ref, condition, environments):
        """Resolve participants and retain the producers used to select them."""
        domain = self.execution_environments(condition, environments)
        self.address_reads = set()
        self.select_controls(domain)
        contexts = self.contexts(domain)
        flags = [bool(self.constant(condition, context)) for context in contexts]
        if any(self.has_value_storage(condition, env) for env in domain):
            operations, reads = [], set()
            self.value_expression(condition, contexts, operations, reads)
            control = self.emit(ref, operations, reads | self.address_reads, set())
            self.control_regions.add(control)
            domain = [{**env, "__controls": (*env.get("__controls", ()), control)} for env in domain]
        return {truth: [e for e, flag in zip(domain, flags) if flag == truth] for truth in (False, True)}

    @staticmethod
    def branch_environment(domain):
        """Keep a scalar branch's physical mask without picking a sample thread."""
        nested = dict(domain[0])
        if "__thread_id" in nested:
            nested.pop("__thread_id")
            nested["__thread_domain"] = tuple(e["__thread_id"] for e in domain)
        return nested

    def value_control(self, ref, expressions, env):
        """Keep data-derived addresses/trip counts behind their actual producers."""
        values = [value for value in expressions if self.has_value_storage(value, env)]
        if not values:
            return env
        self.address_reads = set()
        self.select_controls([env])
        operations, reads = [], set()
        for value in values:
            self.value_expression(value, self.contexts([env]), operations, reads)
        region = self.emit(ref, operations, reads | self.address_reads, set())
        self.control_regions.add(region)
        nested = {**env, "__controls": (*env.get("__controls", ()), region)}
        self.select_controls([nested])
        self.address_reads = set()
        return nested

    def walk(self, ref, env, in_loop=False):
        self.select_controls([env])
        ir = self.ir
        kind, d = ir.kind(ref), ir.data(ref)
        if kind == "tirx.SBlockRealize":
            active = self.condition_domains(ref, d["predicate"], [env])[True]
            if active:
                self.walk(d["block"], self.branch_environment(active), in_loop)
        elif kind == "tirx.SBlock":
            require(not ir.data(d["match_buffers"]), "logical match-buffer aliases require explicit mapping")
            for buffer in ir.data(d["alloc_buffers"]):
                self.allocate(buffer, env)
            if d.get("init"):
                self.walk(d["init"], env, in_loop)
            self.walk(d["body"], env, in_loop)
        elif kind == "tirx.AttrStmt" and ir.data(d["attr_key"]) == "gtsim.origin":
            previous = self.origin
            self.origin = ir.scalar(d["node"], {})
            fences = self.details().get("shared_fences", {})
            if fences.get("entry"):
                self.emit(ref, [], set(), set(), barrier=True)
                self.boundaries.append(dict(region=self.fence, category="compiler_completion",
                                            reason="unconditional lower-IR entry shared fence; zero instruction cost"))
            self.walk(d["body"], env, in_loop)
            for name, args in self.details().get("trailing_controls", []):
                if name == "tirx.tvm_storage_sync":
                    self.emit(ref, [], set(), set(), barrier=True)
                else:
                    self.async_control(ref, name, args)
            self.origin = previous
        elif kind == "tirx.For" and d["kind"] == 1:
            self.parallel_body(ref, [env])
        elif kind == "tirx.BufferStore":
            self.pointwise(ref, self.execution_environments(ref, [env]))
        elif kind == "tirx.IfThenElse":
            branches = self.condition_domains(ref, d["condition"], [env])
            for child, truth in ((d["then_case"], True), (d.get("else_case"), False)):
                participants = branches[truth]
                if child and participants:
                    self.walk(child, self.branch_environment(participants), in_loop)
        elif kind == "tirx.For":
            count, lo = self.constant(d["extent"], env), self.constant(d["min"], env)
            require(d["kind"] in (0, 3) and not d["thread_binding"], "unsupported semantic loop schedule")
            env = self.value_control(ref, (d["min"], d["extent"]), env)
            if count > 8 and not in_loop and not self.concrete_loops:
                self.parameterized_loop(ref, env, count, lo)
            else:
                require(0 <= count <= 65536, "serial tile loop exceeds analysis bound")
                for i in range(lo, lo + count):
                    self.walk(d["body"], {**env, d["loop_var"]: Address(i)}, True)
        else:
            super().walk(ref, env, in_loop)

    def compile(self):
        result = super().compile()
        require(not self.reducer_seeds, "reducer epoch missing finalization")
        require(not self.open_groups and not self.groups, "unwaited AIU groups at semantic kernel exit")
        physical = self.implementation
        used = {v["allocation"] for v in result["views"].values()}
        result["allocations"] = {k: v for k, v in result["allocations"].items() if k in used}
        # Device array declarations omit scalar Bind temporaries. The logical
        # dependency storage still needs a consistent budget; retain both
        # estimates instead of claiming the backend array sum includes them.
        semantic_registers = sum(
            a["bytes"] for a in result["allocations"].values() if a["storage"] == "register"
        )
        physical["semantic_register_bytes"] = semantic_registers
        register_bytes = max(physical["register_bytes"], semantic_registers)
        if register_bytes > physical["register_bytes"]:
            physical["register_source"] = (
                "max(final device local arrays times threads, semantic storage including value bindings); scalar liveness/spill not inferred"
            )
        result["cta"].update(
            register_bytes=register_bytes,
            tsm_bytes=physical["tsm_bytes"],
            source=physical["register_source"],
        )
        result["provenance"] = (
            f"dual-stage semantic tile IR for {self.ir.kernel}; compiler-carried origin association"
        )
        result["assumptions"] = [
            "Tile arithmetic is charged once from semantic domains; lower reduction communication is a supplement, not duplicate arithmetic.",
            "Logical pointwise streaming is a microarchitecture exploration approximation, not a claim about emitted instruction scheduling.",
            "Each semantic memory expression charges its effective-byte union; packed sub-byte values and broadcasts do not multiply physical bytes by scalar consumer count.",
            "Matrix shared-to-register requests are counted from lower-IR fragment loads across participating warps, including repeated addresses; proven matrix regions use resource fill/steady/drain, not a whole-operand read barrier.",
            "Fill/reducer initialization evaluates its scalar value once per semantic invocation, then broadcasts; explicit Let-bound values are reused, separate expression occurrences are not implicitly CSE'd.",
            physical["register_source"],
            "Whole-row reduction completion and physical workspace reuse are preserved; unsupported semantic/physical mappings reject prediction.",
        ]
        result["analysis"].update(
            register_sample_cache=dict(hits=self.register_samples.hits, misses=self.register_samples.misses),
            frontend="dual-stage-tile-ir-v1",
            region_origins=self.region_origins,
            boundaries=self.boundaries,
            reduction_execution_groups=self.reduction_audits,
            implementation=physical,
            layout_nodes={str(k): v for k, v in self.layouts.items()},
        )
        return result


class BundleCompiler:
    """Per-input structural analysis shared by launch-domain specializations.

    Lifetime is one compiler/family, not a global hash cache. Each extraction
    still owns its value state, dependency frontier, allocations and evidence.
    Only validated source structure and pure physical layout maps are reused.
    """

    def __init__(self, bundle, profile, inputs=None, kernel=None, *, evidence=None):
        require(profile.basic, "dual-stage tile input currently supports the basic microarchitecture model")
        require(
            not inputs or all(isinstance(v, list) for v in inputs.values()),
            "tile bundle must be statically bound at compilation; late scalar overrides are forbidden",
        )
        self.bundle, self.profile, self.inputs = bundle, profile, inputs
        stages, self.associations = validate(bundle)
        self.semantic, self.device, self.origins = select_kernel(stages, self.associations, kernel)
        self.envelope = prepare_semantic(self.semantic, self.device)
        self.implementation = implementation_summary(self.device, self.origins)
        for item in self.implementation["operations"].values():
            schedule = item.get("matrix_pipeline")
            if schedule:
                key = f"cube.{schedule['dtype']}.float32"
                grain = [int(x) for x in profile.values[key].split()[:3]]
                if any(a % b for a, b in zip(schedule["mnk"], grain)):
                    item["matrix_pipeline"] = None
                    item["matrix_boundary"] = "lowered instruction does not align with configured Cube granularity"
        self.reduction_groups = ReductionGroups(self.semantic, self.device, self.origins, self.implementation)
        self.shared_layouts = {}
        self.metadata, self.plans = bind_evidence(bundle, self.semantic, self.device,
                                                  self.implementation, evidence)

    def compile(self, coordinates=None, concrete_loops=False):
        extractor = TileExtractor(
            self.semantic, self.device, self.origins, self.inputs, coordinates, concrete_loops, prepared=self
        )
        result = extractor.compile()
        result["request_quantum_bytes"] = 1
        infer_pipeline(
            result,
            extractor.stream_candidates,
            extractor.control_regions,
            self.profile,
            fusion_domains=extractor.fusion_domains,
            periodic=True,
        )
        aggregate_register_chains(result, self.profile, extractor.control_regions)
        calibrate(result, extractor.copy_sites, self.metadata, self.plans)
        from gtsim_sdk_refine import refine, coverage
        refine(result, self.metadata.get("refinements"), self.inputs)
        coverage(result)
        result["analysis"]["origin_associations"] = self.associations
        result["analysis"]["bundle_sha256"] = self.bundle["bundle_sha256"]
        result["analysis"]["compiler_provenance"] = self.bundle["provenance"]
        result["analysis"]["export_seconds"] = self.bundle.get("export_seconds")
        known = {item.get("region") for item in result["analysis"]["boundaries"]}
        for reason in result["analysis"].get("conservative_boundaries", []):
            region = reason.split(":", 1)[0]
            if region not in known:
                result["analysis"]["boundaries"].append(
                    dict(region=region, category="analysis", reason=reason)
                )
        return result


def compile_bundle_specialized(
    bundle, profile, inputs=None, kernel=None, coordinates=None, concrete_loops=False
):
    return BundleCompiler(bundle, profile, inputs, kernel).compile(coordinates, concrete_loops)


def compile_bundle(bundle, profile, inputs=None, kernel=None, *, accumulator_evidence=None, pasm=None,
                   dsl_precision="standard", pasm_file=None, pasm_receipt=None):
    if (accumulator_evidence is None) != (pasm is None):
        raise ValueError("accumulator_evidence and pasm must be provided together")
    evidence = read_evidence(bundle["bundle_sha256"], dsl_precision, pasm_file, pasm_receipt)
    result = _compile_bundle(bundle, profile, inputs, kernel, evidence)
    if accumulator_evidence is not None:
        from gtsim_accumulator_overwrite import apply_accumulator_overwrites

        apply_accumulator_overwrites(result, accumulator_evidence, pasm)
    return result


def _compile_bundle(bundle, profile, inputs, kernel, evidence):
    compiler = BundleCompiler(bundle, profile, inputs, kernel, evidence=evidence)
    try:
        return compiler.compile()
    except SpecializationRequired as error:
        if not any(axis < 3 for axis in error.axes):
            try:
                return compiler.compile(concrete_loops=True)
            except SpecializationRequired as nested:
                error = nested
        from gtsim_region_family import family_document

        return family_document(bundle, inputs, kernel, profile, error, evidence=evidence)
