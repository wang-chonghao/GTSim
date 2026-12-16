"""Tile program validation, domain proofs and accounting.

Keep historical imports stable for callers of the original region API.
"""
from math import prod

from gtsim_region_schema import BITS, SCHEMA, fields, integer, label, number, ordered_graph, require
from gtsim_region_profile import BASIC_MODEL, MODEL, Profile, default_profile
from gtsim_region_cost import COMPUTE_BACKENDS, Operation, Template, operation, template


class Program:
    def __new__(cls, document, profile):
        if document.get("schema") == "gtsim.region.family.v1":
            from gtsim_region_family import ProgramFamily

            return ProgramFamily(document, profile)
        return super().__new__(cls)

    def program_for(self, number):
        return self

    def address_coordinates(self, number, program):
        from gtsim_templates import coordinates

        return coordinates(number, self.document["grid"], self.document.get("swizzle", 0))

    def __init__(self, document, profile):
        self.single_iteration_plans = {}
        fields(
            document,
            (
                "schema",
                "arch",
                "memory_model",
                "provenance",
                "assumptions",
                "grid",
                "launch_origin",
                "lanes",
                "cta",
                "allocations",
                "views",
                "templates",
                "phases",
                "request_quantum_bytes",
                "swizzle",
                "analysis",
            ),
            (
                "schema",
                "arch",
                "memory_model",
                "provenance",
                "assumptions",
                "grid",
                "lanes",
                "cta",
                "allocations",
                "views",
                "templates",
                "phases",
            ),
        )
        require(
            document["schema"] in (SCHEMA, "gtsim.region.v2") and document["arch"] == "ppu15",
            "unsupported region schema/arch",
        )
        require(
            document["memory_model"] in ("explicit-service", "effective-byte-hierarchy"),
            "unsupported region memory model",
        )
        if document["memory_model"] == "effective-byte-hierarchy":
            require(document["schema"] == "gtsim.region.v2", "cache hierarchy requires v2 schema")
            integer(document.get("request_quantum_bytes"), "request_quantum_bytes", 1)
        integer(document.get("swizzle", 0), "swizzle")
        label(document["provenance"])
        require(
            isinstance(document["assumptions"], list) and document["assumptions"], "state model assumptions"
        )
        for assumption in document["assumptions"]:
            label(assumption)
        grid = document["grid"]
        origin = document.get("launch_origin", [0, 0, 0])
        require(isinstance(origin, list) and len(origin) == 3, "launch origin must have three coordinates")
        for coordinate in origin:
            integer(coordinate, "launch origin")
        require(isinstance(grid, list) and len(grid) == 3, "grid must have three extents")
        for n in grid:
            integer(n, "grid", 1)
        self.document, self.profile = document, profile
        self.folded_chains = {
            (chain["phase"], chain["region"])
            for chain in document.get("analysis", {}).get("register_chain_aggregation", {}).get("chains", ())
        }
        self.ctas = prod(grid)
        self.lanes = integer(document["lanes"], "independent lanes/views", 1)
        self.cta = document["cta"]
        fields(
            self.cta,
            ("warps", "register_bytes", "tsm_bytes", "source", "register_budget_kind"),
            ("warps", "register_bytes", "tsm_bytes", "source"),
        )
        label(self.cta["source"])
        integer(self.cta["warps"], "CTA warps", 1)
        for key in ("register_bytes", "tsm_bytes"):
            integer(self.cta[key], key)
        origin = self.cta.get("register_budget_kind", "explicit")
        require(origin in ("tir_estimate", "explicit", "backend"), "invalid register budget kind")
        capacity = profile.count("register_bytes_per_cu")
        estimate = self.cta["register_bytes"]
        charged = min(estimate, capacity) if profile.basic or origin == "tir_estimate" else estimate
        self.register_budget = dict(
            source=origin,
            requested_bytes=estimate,
            charged_bytes=charged,
            capacity_bytes=capacity,
            capped=charged != estimate,
            spill_modeled=False,
        )
        limits = [self.ctas] if profile.basic else [profile.count("max_blocks_per_cu"), profile.count("warp_slots_per_cu") // self.cta["warps"]]
        for key, config in (
            ("register_bytes", "register_bytes_per_cu"),
            ("tsm_bytes", "shared_bytes_per_cu"),
        ):
            amount = charged if key == "register_bytes" else self.cta[key]
            if amount:
                limits.append(profile.count(config) // amount)
        self.residency = min(limits)
        require(self.residency > 0, "CTA exceeds CU residency capacity; no implicit spill")
        self.allocations = document["allocations"]
        for name, alloc in self.allocations.items():
            label(name)
            fields(
                alloc,
                ("storage", "bytes", "slots", "lane_stride", "cta_stride"),
                ("storage", "bytes", "slots", "lane_stride"),
            )
            require(alloc["storage"] in ("register", "tsm", "global"), "unsupported allocation storage")
            integer(alloc["bytes"], "allocation bytes", 1)
            integer(alloc["slots"], "slots", 1)
            integer(alloc["lane_stride"], "lane stride")
            integer(alloc.get("cta_stride", 0), "CTA stride")
        for storage, budget in (("register", "register_bytes"), ("tsm", "tsm_bytes")):
            used = sum(self.footprint(a) for a in self.allocations.values() if a["storage"] == storage)
            require(used <= self.cta[budget], f"{storage} allocation footprint exceeds CTA budget")
        if profile.basic:
            footprint = sum(self.footprint(a) + (self.ctas - 1) * a.get("cta_stride", 0)
                            for a in self.allocations.values() if a["storage"] == "global")
            require(footprint <= profile.count("dram_size_bytes"), "global allocation footprint exceeds HBM capacity")
        self.views = document["views"]
        for name, view in self.views.items():
            label(name)
            fields(
                view,
                ("allocation", "offset", "shape", "dtype", "ranges", "shift"),
                ("allocation", "offset", "shape", "dtype"),
            )
            require(view["allocation"] in self.allocations, f"unknown allocation for {name}")
            integer(view["offset"], "view offset")
            require(
                view["dtype"] in BITS and isinstance(view["shape"], list) and view["shape"],
                "invalid view type/shape",
            )
            for n in view["shape"]:
                integer(n, "view shape", 1)
            shift = view.get("shift", [0] * 5)
            require(
                isinstance(shift, list) and len(shift) == 5 and all(type(c) is int for c in shift),
                "view shift must have five integer coefficients",
            )
            if "ranges" in view:
                require(document["schema"] == "gtsim.region.v2", "sparse views require v2")
                require(view["ranges"], "empty sparse view")
                last = -1
                for lo, hi in view["ranges"]:
                    require(
                        type(lo) is int and type(hi) is int and 0 <= lo < hi and lo >= last,
                        "invalid sparse view ranges",
                    )
                    last = hi
                require(
                    last <= self.allocations[view["allocation"]]["bytes"], "sparse view outside allocation"
                )
            require(
                view["offset"] + self.view_bytes(view) <= self.allocations[view["allocation"]]["bytes"],
                f"view {name} exceeds allocation",
            )
        templates = [template(raw, profile, self.views) for raw in document["templates"]]
        self.templates = {t.name: t for t in templates}
        require(len(templates) == len(self.templates), "duplicate region template IDs")
        for t in templates:
            for op in t.operations:
                if op.memory:
                    require(
                        document["memory_model"] == "effective-byte-hierarchy",
                        "memory operation requires cache hierarchy",
                    )
                    alloc = self.allocations.get(op.memory["allocation"])
                    require(
                        alloc and alloc["storage"] == "global",
                        "memory operation must name a global allocation",
                    )
                elif document["memory_model"] == "effective-byte-hierarchy":
                    require(
                        not any(r.startswith(("device:", "ce:")) or r == "cu:KVD" for r in op.service),
                        "explicit memory ports cannot bypass the cache/NoC hierarchy",
                    )
        self.phases = document["phases"]
        require(isinstance(self.phases, list) and self.phases, "empty program")
        for phase in self.phases:
            self.validate_phase(phase)
            for region in phase["regions"]:
                for op in self.templates[region["template"]].operations:
                    if op.memory:
                        size = self.allocations[op.memory["allocation"]]["bytes"]
                        extents = [*grid, phase["iterations"], self.lanes]
                        # Swizzle permutes the grid and does not change its bounds.
                        shift = op.memory.get("shift", [0] * 5)
                        low = sum(min(0, c * (n - 1)) for c, n in zip(shift, extents))
                        high = sum(max(0, c * (n - 1)) for c, n in zip(shift, extents))
                        require(
                            op.memory["ranges"][0][0] + low >= 0
                            and op.memory["ranges"][-1][1] + high <= size,
                            "memory address outside allocation over launch/loop domain",
                        )
        require(len({p["id"] for p in self.phases}) == len(self.phases), "duplicate phase IDs")
        if document["schema"] == "gtsim.region.v2":
            self.validate_global_writers()

    def validate_global_writers(self):
        """Prove ordinary writes from different CTAs are disjoint, without a grid DAG.

        Geometry is merged using one cursor per CTA. Atomic updates deliberately
        share addresses and are instead serialized by the memory backend.
        """
        import heapq
        from gtsim_templates import coordinates
        from gtsim_region_memory import union

        patterns = {}
        for phase in self.phases:
            for region in phase["regions"]:
                for op in self.templates[region["template"]].operations:
                    if op.memory and op.memory["access"] == "write":
                        patterns.setdefault(op.memory["allocation"], []).append(
                            (op.memory, phase["iterations"])
                        )
        if not patterns or self.ctas == 1:
            return
        require(
            self.ctas <= 65536,
            "ordinary-write disjointness exceeds bounded grid-geometry proof; use a symbolic partition",
        )
        for allocation, accesses in patterns.items():
            require(
                sum(len(op["ranges"]) * n * self.lanes for op, n in accesses) <= 65536,
                "ordinary-write domain exceeds bounded range proof",
            )
            translations = {tuple(op.get("shift", [0] * 5)[:3]) for op, _ in accesses}
            require(
                len(translations) == 1,
                "different translations for ordinary writes require a stronger alias proof",
            )
            coefficients = next(iter(translations))
            intervals = []
            for op, count in accesses:
                shift = op.get("shift", [0] * 5)
                for iteration in range(count):
                    for lane in range(self.lanes):
                        offset = iteration * shift[3] + lane * shift[4]
                        intervals.extend((a + offset, b + offset) for a, b in op["ranges"])
            base_ranges = union(intervals)

            def translated(cta):
                xyz = coordinates(cta, self.document["grid"], self.document.get("swizzle", 0))
                offset = sum(a * b for a, b in zip(xyz, coefficients))
                for a, b in base_ranges:
                    yield a + offset, b + offset, cta

            streams = [translated(cta) for cta in range(self.ctas)]
            previous_end = -1
            previous_owner = None
            for start, end, owner in heapq.merge(*streams):
                require(
                    start >= previous_end or owner == previous_owner,
                    f"unproved cross-CTA ordinary writes to {allocation}; preserve atomic semantics or partition views",
                )
                if end > previous_end:
                    previous_end, previous_owner = end, owner

    def footprint(self, alloc):
        return (alloc["bytes"] + (self.lanes - 1) * alloc["lane_stride"]) * alloc["slots"]

    @staticmethod
    def view_bytes(view):
        return (prod(view["shape"]) * BITS[view["dtype"]] + 7) // 8

    def overlaps(self, first, second):
        a, b = self.views[first], self.views[second]
        if "ranges" in a or "ranges" in b:
            from gtsim_region_memory import overlaps

            return a["allocation"] == b["allocation"] and overlaps(
                a.get("ranges", [(a["offset"], a["offset"] + self.view_bytes(a))]),
                b.get("ranges", [(b["offset"], b["offset"] + self.view_bytes(b))]),
            )
        return (
            a["allocation"] == b["allocation"]
            and a["offset"] < b["offset"] + self.view_bytes(b)
            and b["offset"] < a["offset"] + self.view_bytes(a)
        )

    def validate_phase(self, phase):
        fields(
            phase,
            ("id", "iterations", "window", "regions", "boundary_reason", "window_kind"),
            ("id", "iterations", "window", "regions", "boundary_reason"),
        )
        label(phase["id"])
        label(phase["boundary_reason"])
        count = integer(phase["iterations"], "iterations", 1)
        integer(phase["window"], "iteration window", 1)
        window_kind = phase.get("window_kind", "semantic")
        require(window_kind in ("semantic", "software", "conservative"), "unknown iteration window kind")
        require(
            window_kind != "conservative" or phase["window"] == 1,
            "conservative unproved loop schedule must remain serial",
        )
        concurrent = window_kind == "software" or phase["window"] > 1
        regions = phase["regions"]
        # Alias proofs must cover the entire loop domain, not just iteration 0.
        # A common grid translation cancels; differing translations require a
        # stronger symbolic proof, so do not silently accept them here.
        from gtsim_region_memory import union, overlaps

        domains = {}
        translations = {}
        written = {self.views[v]["allocation"] for r in regions for v in r["writes"]}
        for r in regions:
            for v in r["reads"] + r["writes"]:
                require(v in self.views, f"unknown access view {v}")
            for op in self.templates[r["template"]].operations:
                if not op.memory:
                    continue
                access = op.memory
                names = r["reads"] if access["access"] == "read" else r["writes"]
                declared = union(
                    pair
                    for v in names
                    if self.views[v]["allocation"] == access["allocation"]
                    and self.views[v].get("shift", [0] * 5) == access.get("shift", [0] * 5)
                    for pair in self.views[v].get(
                        "ranges",
                        [(self.views[v]["offset"], self.views[v]["offset"] + self.view_bytes(self.views[v]))],
                    )
                )
                require(
                    union([*declared, *access["ranges"]]) == declared,
                    "memory operation footprint must be declared by matching read/write views",
                )
            for v in r["reads"] + r["writes"]:
                view = self.views[v]
                allocation = view["allocation"]
                shift = view.get("shift", [0] * 5)
                ranges = view.get("ranges", [(view["offset"], view["offset"] + self.view_bytes(view))])
                extents = [*self.document["grid"], count, self.lanes]
                low = sum(min(0, c * (n - 1)) for c, n in zip(shift, extents))
                high = sum(max(0, c * (n - 1)) for c, n in zip(shift, extents))
                require(
                    ranges[0][0] + low >= 0 and ranges[-1][1] + high <= self.allocations[allocation]["bytes"],
                    "view outside allocation over launch/loop domain",
                )
                if allocation in written:
                    translation = tuple(c if n > 1 else 0 for c, n in zip(shift[:3], extents[:3]))
                    require(
                        translation == translations.setdefault(allocation, translation),
                        "different CTA translations require a stronger alias proof",
                    )
                iterations = count if shift[3] else 1
                require(iterations * len(ranges) <= 65536, "view loop-alias proof exceeds bounded domain")
                domains[v] = union(
                    (a + i * shift[3], b + i * shift[3]) for i in range(iterations) for a, b in ranges
                )
        names = [r["id"] for r in regions]
        region_ids = set(names)
        require(names and len(names) == len(region_ids), "empty/duplicate region instance IDs")
        for r in regions:
            fields(
                r,
                ("id", "template", "depends", "reads", "writes"),
                ("id", "template", "depends", "reads", "writes"),
            )
            label(r["id"])
            require(r["template"] in self.templates, "unknown region template")
            for v in r["reads"] + r["writes"]:
                require(v in self.views, f"unknown access view {v}")
            for v in r["writes"]:
                alloc = self.allocations[self.views[v]["allocation"]]
                require(
                    self.document["schema"] == "gtsim.region.v2"
                    or self.lanes == 1
                    or alloc["lane_stride"] >= alloc["bytes"],
                    "cross-lane writes may alias; separate/disjoint views required in v1",
                )
                require(
                    self.document["schema"] == "gtsim.region.v2"
                    or alloc["storage"] != "global"
                    or self.ctas == 1
                    or alloc.get("cta_stride", 0) >= self.footprint(alloc),
                    "cross-CTA writes may alias; atomics are not supported by region v1",
                )
            seen = set()
            for dep in r["depends"]:
                fields(
                    dep,
                    ("region", "distance", "lanes", "view", "event", "reason", "initial"),
                    ("region", "distance", "lanes", "view", "event", "reason"),
                )
                require(
                    dep["region"] in region_ids and dep["view"] in self.views, "unknown dependency region/view"
                )
                distance = integer(dep["distance"], "iteration distance")
                require(distance < count or count == 1, "dependency distance outside iteration domain")
                require(
                    dep["lanes"] in ("same", "all") and dep["event"] == "complete",
                    "unsupported dependency event/scope",
                )
                label(dep["reason"])
                require(
                    distance == 0 or dep.get("initial") == "ready",
                    "loop-carried edge needs initial=ready assertion",
                )
                key = (dep["region"], distance, dep["lanes"], dep["view"], dep["event"])
                require(key not in seen, "duplicate dependency event")
                seen.add(key)
        # Different views can legitimately carry separate edges from the same source.
        order = ordered_graph(
            names,
            {
                r["id"]: list(dict.fromkeys(d["region"] for d in r["depends"] if not d["distance"]))
                for r in regions
            },
        )
        predecessors = {r["id"]: r["depends"] for r in regions}
        if self.document["schema"] == "gtsim.region.v2" and self.lanes > 1:
            # Private row allocations are disjoint by construction. Shared
            # allocations (notably global outputs) instead need a proof using
            # their actual lane translations, not a fabricated lane_stride.
            accesses = {}
            for region in regions:
                for write, views in ((False, region["reads"]), (True, region["writes"])):
                    for view in views:
                        allocation = self.views[view]["allocation"]
                        spec = self.allocations[allocation]
                        if allocation in written and spec["lane_stride"] < spec["bytes"]:
                            accesses[view] = accesses.get(view, False) or write
            for a, aw in accesses.items():
                av = self.views[a]
                for b, bw in accesses.items():
                    bv = self.views[b]
                    if av["allocation"] != bv["allocation"] or not (aw or bw):
                        continue
                    for left in range(self.lanes):
                        aa = left * av.get("shift", [0] * 5)[4]
                        for right in range(self.lanes):
                            if left == right:
                                continue
                            bb = right * bv.get("shift", [0] * 5)[4]
                            require(
                                not overlaps(
                                    [(lo + aa, hi + aa) for lo, hi in domains[a]],
                                    [(lo + bb, hi + bb) for lo, hi in domains[b]],
                                ),
                                "cross-lane shared accesses may alias; independent rows unproved",
                            )
        positions = {name: i for i, name in enumerate(names)}
        ancestors = {}
        for name in order:
            mask = 0
            for dep in predecessors[name]:
                if not dep["distance"]:
                    parent = dep["region"]
                    mask |= ancestors[parent] | (1 << positions[parent])
            ancestors[name] = mask

        from functools import lru_cache

        def precedes(source, target, distance):
            # Same-iteration order is a DAG transitive closure. Bitsets avoid
            # repeating a graph walk (and caching a pair) for every alias pair
            # in a large directly extracted control domain.
            if distance == 0:
                return bool(ancestors[target] & (1 << positions[source]))
            return carried_precedes(source, target, distance)

        @lru_cache(maxsize=None)
        def carried_precedes(source, target, distance):
            pending, visited = [(target, distance)], set()
            while pending:
                node, left = pending.pop()
                if (node, left) in visited:
                    continue
                visited.add((node, left))
                for d in predecessors[node]:
                    remain = left - d["distance"]
                    if remain < 0:
                        continue
                    if d["region"] == source and remain == 0:
                        return True
                    pending.append((d["region"], remain))
            return False

        # Prove same-iteration hazards through the byte-range access frontier.
        # Once each required predecessor is ordered, earlier hazards follow by
        # transitivity. This is equivalent to checking every alias pair, without
        # comparing thousands of sparse views against all earlier statements.
        from gtsim_ranges import Dependencies, Span

        frontier = Dependencies()
        region_by_id = {region["id"]: region for region in regions}
        for name in order:
            region = region_by_id[name]
            node = positions[name]
            for write, views in ((False, region["reads"]), (True, region["writes"])):
                for view in dict.fromkeys(views):
                    allocation = self.views[view]["allocation"]
                    if allocation not in written:
                        continue
                    spans = [Span((allocation,), lo, hi) for lo, hi in domains[view]]
                    for _, parent in frontier.access(spans, node, write=write, release="D", normalized=True):
                        if parent != node:
                            require(
                                precedes(names[parent], name, 0),
                                f"unordered alias access: {names[parent]} / {name} ({view})",
                            )
        if not concurrent or count == 1:
            return

        # Require explicit RAW/WAR/WAW order, including overwrite after the last
        # consumer in the previous physical buffer slot. Registers are storage too.
        for a in regions:
            for b in regions:
                for av in a["reads"] + a["writes"]:
                    for bv in b["reads"] + b["writes"]:
                        if (
                            self.views[av]["allocation"] != self.views[bv]["allocation"]
                            or not overlaps(domains[av], domains[bv])
                            or (av not in a["writes"] and bv not in b["writes"])
                        ):
                            continue
                        # A translated view can name a different physical slot
                        # in each iteration. Validate real overlap, not the
                        # allocation's nominal slot count or domain-union alias.
                        if concurrent:
                            if self.document["schema"] == "gtsim.region.v1":
                                slots = self.allocations[self.views[av]["allocation"]]["slots"]
                                if count > slots:
                                    require(
                                        precedes(a["id"], b["id"], slots),
                                        f"missing buffer reuse/feedback edge: {a['id']} -> {b['id']} distance {slots}",
                                    )
                                continue
                            from gtsim_region_pipeline import conflicts

                            left = dict(
                                reads=[av] if av in a["reads"] else [],
                                writes=[av] if av in a["writes"] else [],
                            )
                            right = dict(
                                reads=[bv] if bv in b["reads"] else [],
                                writes=[bv] if bv in b["writes"] else [],
                            )
                            for distance in range(1, count):
                                if conflicts(self.document, left, right, distance, count):
                                    require(
                                        precedes(a["id"], b["id"], distance),
                                        f"missing buffer reuse/feedback edge: {a['id']} -> {b['id']} distance {distance}",
                                    )

    def summary(self):
        work, service, regions = {}, {}, 0
        for phase in self.phases:
            factor = self.ctas * self.lanes * phase["iterations"]
            regions += factor * len(phase["regions"])
            for region in phase["regions"]:
                t = self.templates[region["template"]]
                for unit, amount in t.work.items():
                    work[unit] = work.get(unit, 0) + factor * amount
                for op in t.operations:
                    for resource, amount in op.service.items():
                        if not resource.startswith("private:"):
                            service[resource] = service.get(resource, 0) + factor * amount
                for stage in (t.bulk, t.drain_service or {}):
                    for resource, amount in stage.items():
                        if not resource.startswith("private:"):
                            service[resource] = service.get(resource, 0) + factor * amount
        return {
            "ctas": self.ctas,
            "regions": regions,
            "work": work,
            "physical_service_cycles": service,
            "resident_ctas_per_cu": self.residency,
            "register_budget": self.register_budget,
            "dependency_calibrations": {
                k: v for k, v in self.profile.values.items() if (not self.profile.basic or (self.profile.calibration and self.profile.calibration.dependency_latency)) and k.startswith("dependency.")
            },
            "templates": len(self.templates),
            "operation_templates": sum(len(t.operations) + len(t.pipeline_operations) for t in self.templates.values()),
            "cost_sources": sorted({op.source for t in self.templates.values() for op in t.operations + t.pipeline_operations}),
        }
