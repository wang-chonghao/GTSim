"""ISSUE 17: compare reviewed offline SDK output with the same unmodified IR."""

import base64
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from region_bundle import load, BundleCompiler, Profile, default_profile, Program, Simulator
from region_memory import memory_program
from gtsim_copy_waits import (RegisterConflict, bind_evidence, lower_copy_waits, parse_schedule, read_evidence,
                              calibrate, summarize)


def synthetic(batch):
    lines = []
    for first in range(0, 8, batch):
        for i in range(first, first + batch):
            lines.append(f"vmem.ld.b32x4 vreg[{4*i}:{4*i+3}], [{i*512}] @vreg[60:61]")
        lines.append("s.wait vldcnt(0)")
        for i in range(first, first + batch):
            lines.append(f"tsm.st.b32x4 vreg[{4*i}:{4*i+3}], [{i*512}]")
    spec = dict(lines=[1, len(lines)], rounds=8, warps=1, lane_bytes=16, allocation="data", kind="sync")
    return lines, spec


class RollingWaitTests(unittest.TestCase):
    def test_wide_address_math_does_not_clobber_payload(self):
        seq,spec=synthetic(8)
        seq[1:1]=['s.cnvt.u64.u32 sreg[10:11], sreg2',
                  's.mulw.u64.u32 sreg[12:13], sreg10, sreg2',
                  'v.cnvt.i64.i32 vreg[44:45], vreg50']
        spec['lines']=[1,len(seq)]
        self.assertEqual(len(parse_schedule(seq,spec)['groups']),1)
        seq[3]='v.cnvt.i64.i32 vreg[44:45], vreg3'
        with self.assertRaises(ValueError):
            parse_schedule(seq,spec)
        seq[3]='v.cnvt.i64.i32 vreg[2:3], vreg50'
        with self.assertRaises(ValueError):
            parse_schedule(seq,spec)

    def test_partially_outstanding(self):
        raw, spec = synthetic(8)
        seq = [raw[0],raw[1],"s.wait vldcnt(1)",raw[9],raw[2],
               "s.wait vldcnt(1)",raw[10],"s.wait vldcnt(0)",raw[11]]
        spec.update(rounds=3,lines=[1,len(seq)])
        with self.assertRaises(ValueError):
            parse_schedule(seq,spec)
        spec["counter"] = "ordered_vector_loads"
        plan = dict(parse_schedule(seq,spec),spec=spec,addresses=small_plan(8)["addresses"][:3])
        ops = lower_copy_waits(copy_ops(1536),plan)
        deps = {op["id"]:op["depends"] for op in ops}
        self.assertEqual(deps["ld1w0"],[])
        self.assertEqual(deps["ld2w0"],["ld0w0"])
        self.assertEqual(deps["st0w0"],["ld0w0"])
        self.assertIn("ld1w0",deps["st1w0"])
        self.assertNotIn("ld2w0",deps["st1w0"])
        self.assertEqual(sum(o.get("bytes",0) for o in ops),1536)


def copy_ops(size=4096):
    return [dict(id="read", kind="memory", depends=[], access="read", allocation="data",
                 ranges=[[0, size]], logical_bytes=size, path="kvd", repeat=1),
            dict(id="write", kind="port", depends=["read"], port="TSM", bytes=size)]


def small_plan(batch):
    lines, spec = synthetic(batch)
    return dict(parse_schedule(lines, spec), spec=spec,
                addresses=[[[[i*512, (i+1)*512]]] for i in range(8)])


def pair(address, between=(), *, store_first=False, **options):
    lines = ["vmem.ld.b32x4 vreg[0:3], [0] @vreg[60:61]"]
    first_store = "tsm.st.b32x4 vreg[0:3], [0]"
    if store_first:
        lines.extend(["s.wait vldcnt(0)", first_store])
    lines.extend(between)
    lines.extend([f"vmem.ld.b32x4 vreg[4:7], {address}", "s.wait vldcnt(0)"])
    if not store_first:
        lines.append(first_store)
    lines.append("tsm.st.b32x4 vreg[4:7], [512]")
    spec = dict(kind="sync", lines=[1, len(lines)], rounds=2, warps=1, lane_bytes=16,
                allocation="data", load_addresses=["[0] @vreg[60:61]", address], **options)
    return dict(parse_schedule(lines, spec), spec=spec, addresses=[[[[0, 512]]], [[[512, 1024]]]])


class CopyWaitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = Profile(default_profile(), model="basic")
        cls.old = load("coverage/mhc_pre_gemm")
        cls.evidence = read_evidence(cls.old["bundle_sha256"], "pasm")
        cls.compiler = BundleCompiler(cls.old, cls.profile, evidence=cls.evidence)

    def test_load_operand_raw_and_shared_read_only_base(self):
        independent = pair("[512] @vreg[60:61]")
        self.assertEqual([g["rounds"] for g in independent["groups"]], [[0, 1]])
        self.assertEqual(len(lower_copy_waits(copy_ops(1024), independent)), 2)
        for address, conflict in (("[512] @vreg[0:1]", ["vreg0", "vreg1"]),
                                  ("[512] @vreg[3:4]", ["vreg3"]),
                                  ("[vreg2 * 0x4] @vreg[60:61]", ["vreg2"]),
                                  ("[512] @vreg[60:61], !vreg1", ["vreg1"])):
            with self.subTest(address=address), self.assertRaises(RegisterConflict) as error:
                pair(address)
            self.assertEqual(error.exception.details,
                             dict(producer_line=1, consumer_line=2, registers=conflict))
        with self.assertRaisesRegex(RegisterConflict, "unreviewed address input"):
            pair("[512] @vreg[60:61]", address_live_ins=["emsk", "vreg60"])

    def test_reaching_definitions_across_stores_alu_and_unrelated_loads(self):
        with self.assertRaisesRegex(RegisterConflict, "unknown register effect") as error:
            pair("[vreg8] @vreg[60:61]", ["v.unknown.b32 vreg8, vreg1"])
        self.assertEqual(error.exception.details, dict(producer_line=1, consumer_line=2, registers=["vreg1"]))
        with self.assertRaisesRegex(RegisterConflict, "RAW before proven wait"):
            pair("[vreg8] @vreg[60:61]", ["v.mov.b32 vreg8, vreg2"])
        with self.assertRaisesRegex(RegisterConflict, "RAW before proven wait"):
            pair("[vreg8] @vreg[60:61]", ["v.and.b32 vreg8, vreg0, 0x0"])
        with self.assertRaisesRegex(RegisterConflict, "runtime address"):
            pair("[512] @vreg[60:61], sreg2", ["v.cmp.gt.i32 sreg2, vreg1, vreg20"], store_first=True)
        with self.assertRaisesRegex(RegisterConflict, "runtime address") as error:
            pair("[512] @vreg[0:1]", store_first=True)
        self.assertEqual(error.exception.details["consumer_line"], 4)
        with self.assertRaisesRegex(RegisterConflict, "runtime address") as error:
            pair("[sreg2] @vreg[60:61]", ["v.shll.b32 vreg8, vreg1, 0x2",
                                           "v.cmp.gt.i32 sreg2, vreg8, vreg20"], store_first=True)
        self.assertEqual(error.exception.details, dict(producer_line=1, consumer_line=6, registers=["sreg2"]))
        with self.assertRaisesRegex(RegisterConflict, "via vreg1"):
            pair("[512] @vreg[0:1]", ["v.mov.b32 vreg0, vreg60"], store_first=True)
        redefined = pair("[512] @vreg[0:1]", ["v.mov.b32 vreg0, vreg60", "v.mov.b32 vreg1, vreg61"],
                         store_first=True)
        self.assertEqual(len(redefined["groups"]), 2)
        for waited in (False, True):
            index = ["vmem.ld.b32 vreg9, [0] @vreg[24:25]"]
            if waited:
                index.append("s.wait vldcnt(0)")
            with self.subTest(waited=waited), self.assertRaises(RegisterConflict) as error:
                pair("[vreg9] @vreg[60:61]", index, unrelated_loads=[2])
            self.assertEqual(error.exception.details["producer_line"], 2)
            self.assertEqual(error.exception.details["registers"], ["vreg9"])

    def test_proved_wait_precedes_address_use_in_runtime(self):
        # The input of AND must be ready. A zero mask proves the resulting offset.
        plan = pair("[512 + vreg8] @vreg[60:61]", ["s.wait vldcnt(0)", "v.and.b32 vreg8, vreg0, 0x0"])
        self.assertEqual([g["rounds"] for g in plan["groups"]], [[0], [1]])
        plan["spec"]["warps"] = 2
        plan["addresses"] = [[[[0, 512]], [[1024, 1536]]], [[[512, 1024]], [[1536, 2048]]]]
        doc = memory_program(2048, repeat=1)
        doc["request_quantum_bytes"] = 1
        operations = lower_copy_waits(copy_ops(2048), plan)
        doc["templates"][0]["operations"] = operations
        events = []
        result = Simulator(Program(doc, self.profile), events.append).run()
        times = {(e["event"], e["operation"]): e["cycle"] for e in events if "operation" in e}
        self.assertEqual(times["operation_ready", "ld0w0"], times["operation_ready", "ld0w1"])
        for warp in range(2):
            first, second = f"ld0w{warp}", f"ld1w{warp}"
            self.assertEqual(next(op for op in operations if op["id"] == second)["depends"], [first])
            self.assertEqual(times["operation_ready", second], times["operation_complete", first])
            self.assertLess(times["operation_ready", second], times["operation_complete", f"st0w{warp}"])
        self.assertEqual(result["memory_stats"]["submitted_bytes"], 2048)
        self.assertEqual(sum(op.get("bytes", 0) for op in operations), 2048)

    def test_conflict_falls_back_per_origin_with_diagnostic(self):
        receipt = json.loads(base64.b64decode(self.evidence["receipt"]))
        specs = next(iter(receipt["kernels"].values()))["copies"]
        asm = gzip.decompress(base64.b64decode(self.evidence["assembly"])).decode().splitlines(True)
        first = specs["op2"]["lines"][0]
        # Read a still-pending result as an index. Update the receipt too.
        asm[first] = "vmem.ld.b32 vreg90, [vreg17] @vreg[8:9]\n"
        specs["op2"]["unrelated_loads"] = [first + 1]
        raw = "".join(asm).encode()
        receipt["pasm_sha256"] = hashlib.sha256(raw).hexdigest()
        evidence = dict(assembly=base64.b64encode(raw), receipt=base64.b64encode(json.dumps(receipt).encode()))
        metadata, plans = self.bind(evidence)
        ops = copy_ops(16384)
        ops[0].update(allocation="global0", ranges=[[i*32768, i*32768+512] for i in range(32)])
        for names, status in ((["op2"], "uncalibrated"), (["op2", "op6"], "partial")):
            doc = dict(grid=[1, 1, 1], analysis={}, templates=[
                dict(id=n, evidence="IR", operations=deepcopy(ops)) for n in names],
                phases=[dict(iterations=1, regions=[dict(id=n, template=n) for n in names])])
            sites = {n: dict(origin=n, kind="sync", zero_fill_elements=0) for n in names}
            calibrate(doc, sites, metadata, plans)
            audit = doc["analysis"]["copy_calibration"]
            self.assertEqual(audit["status"], status)
            self.assertEqual(audit["covered_bytes"], 16384 * (len(names) - 1))
            self.assertEqual(doc["templates"][0]["operations"], ops)
            failure = audit["origins"]["op2"]
            self.assertIn("RAW before proven wait", failure["reason"])
            self.assertEqual(failure["conflict"], dict(producer_line=first, consumer_line=first + 1,
                                                       registers=["vreg17"]))
            self.assertEqual(failure["covered_bytes"], 0)

    def test_same_bytes_different_readiness(self):
        results = []
        for batch in (1, 4):
            plan = small_plan(batch)
            ops = lower_copy_waits(copy_ops(), plan)
            self.assertEqual(len(ops), 16 // batch)
            self.assertEqual(sum(op.get("bytes", 0) for op in ops), 4096)
            self.assertEqual(sum(op.get("logical_bytes", 0) for op in ops), 4096)
            doc = memory_program(4096, repeat=1)
            doc["request_quantum_bytes"] = 1
            doc["templates"][0]["operations"] = ops
            results.append(Simulator(Program(doc, self.profile)).run())
        self.assertGreater(results[0]["cycles"], results[1]["cycles"])
        self.assertEqual(results[0]["accounting"]["work"], results[1]["accounting"]["work"])

    def test_load_dependencies_do_not_wait_for_store_or_other_warps(self):
        for plan in self.compiler.plans.values():
            self.assertEqual(len(plan["groups"]), 8)
            ops = copy_ops(16384)
            ops[0].update(allocation="global0", ranges=[[i*32768, i*32768+512] for i in range(32)])
            refined = lower_copy_waits(ops, plan)
            self.assertEqual(len(refined), 64)
            for i in range(8):
                for w in range(4):
                    read, store = refined[(4*i+w)*2:][:2]
                    self.assertEqual(read["depends"], [f"ld{i-1}w{w}"] if i else [])
                    self.assertEqual(store["depends"], [read["id"]])
                    self.assertEqual(store["bytes"], 512)

    def test_mixed_paths_and_real_gqa_nonzero_wait(self):
        paths = self.compiler.implementation["operations"]
        self.assertEqual(paths["op2"]["copy_kinds"], ["sync"])
        self.assertEqual(paths["op4"]["copy_kinds"], ["async"])
        b = load("coverage/gqa_decode_ppu")
        c = BundleCompiler(b, self.profile, evidence=read_evidence(b["bundle_sha256"], "pasm"))
        self.assertEqual(set(c.plans), {"op4", "op19"})
        self.assertEqual(c.implementation["operations"]["op0"]["copy_kinds"], ["sync"])
        for plan in c.plans.values():
            self.assertEqual(len(plan["groups"]), 16)
            self.assertEqual(plan["addresses"][0][0], [[0, 256], [2048, 2304]])
            self.assertTrue(all(len(warp) == 2 for row in plan["addresses"] for warp in row))
            self.assertEqual(sum(end-start for row in plan["addresses"] for warp in row
                                 for start, end in warp), 32768)
        k = c.plans["op4"]
        wait = next(w for w in k["waits"] if w["threshold"] == 29)
        self.assertIn(747, wait["completed"])
        self.assertEqual(k["groups"][0]["stores"], [795])
        self.assertEqual(k["groups"][0]["registers"], ["vreg[114:117]"])
        self.assertTrue(all(x <= 747 for x in wait["completed"]))
        self.assertTrue(all(w["threshold"] == 0 for w in c.plans["op19"]["waits"]))

    def test_direct_routes_and_second_kernel(self):
        for name, kind, count in (("gemm4096", "aiu", 4), ("attention10k", "aiu", 7),
                                  ("mhc_pre_gemm_new", "async", 6), ("mhc_pre_fuse_new", "sync", 3)):
            with self.subTest(name=name):
                b = load("issue17/" + name)
                c = BundleCompiler(b, self.profile, evidence=read_evidence(b["bundle_sha256"], "pasm"))
                paths = [op["copy_kinds"] for op in c.implementation["operations"].values() if op["copy_kinds"]]
                self.assertEqual(paths, [[kind]] * count)
                self.assertEqual(len(c.plans), count if kind != "sync" else 0)
                self.assertTrue(all(p["path_verified"] and "groups" not in p for p in c.plans.values()))
        fuse = BundleCompiler(load("coverage/mhc_pre_fuse"), self.profile)
        self.assertEqual(fuse.implementation["operations"]["op22"]["copy_kinds"], ["sync"])
        self.assertFalse(fuse.plans)

    def test_explicit_inputs_and_mode_identity(self):
        with patch("pathlib.Path.read_bytes", side_effect=AssertionError("unexpected evidence read")):
            self.assertIsNone(read_evidence(self.old["bundle_sha256"], "standard"))
            standard = BundleCompiler(self.old, self.profile)
        self.assertNotEqual(standard.metadata["cache_key"], self.compiler.metadata["cache_key"])
        with self.assertRaises(ValueError):
            read_evidence(self.old["bundle_sha256"], "standard", "unused.s")
        with tempfile.TemporaryDirectory() as root:
            asm = Path(root) / "kernel.s"
            with self.assertRaises(FileNotFoundError):
                read_evidence(self.old["bundle_sha256"], "pasm", asm)
            asm.write_bytes(gzip.decompress(base64.b64decode(self.evidence["assembly"])))
            with self.assertRaises(FileNotFoundError):
                read_evidence(self.old["bundle_sha256"], "pasm", asm)
            asm.with_suffix(".json").write_bytes(base64.b64decode(self.evidence["receipt"]))
            self.assertEqual(self.bind(read_evidence(self.old["bundle_sha256"], "pasm", asm))[0],
                             self.compiler.metadata)

    def bind(self, evidence):
        c = self.compiler
        return bind_evidence(self.old, c.semantic, c.device, c.implementation, evidence)

    def test_unmatched_provenance_is_fatal_and_bad_slice_is_local(self):
        manifest = json.loads(base64.b64decode(self.evidence["receipt"]))
        def encode(r, asm=None):
            data = dict(self.evidence, receipt=base64.b64encode(json.dumps(r).encode()).decode())
            if asm is not None:
                data["assembly"] = base64.b64encode(asm).decode()
            return data

        for key in ("target", "tilelang", "sdk", "options", "pasm_sha256", "bundle_sha256", "kernels"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.bind(encode(dict(manifest, **{key: "wrong"})))
        changed = deepcopy(manifest)
        next(iter(changed["kernels"].values()))["parameters"][0]["shape"][0] += 1
        with self.assertRaises(ValueError):
            self.bind(encode(changed))
        asm = gzip.decompress(base64.b64decode(self.evidence["assembly"]))
        altered = asm.replace(b"vmem.ld.b32x4", b"vmem.spill.b32x4", 1)
        with self.assertRaises(ValueError):
            self.bind(encode(manifest, altered))
        changed = dict(manifest, pasm_sha256=hashlib.sha256(altered).hexdigest())
        metadata, plans = self.bind(encode(changed, altered))
        self.assertNotEqual(self.compiler.metadata["cache_key"], metadata["cache_key"])
        self.assertIn("reason", plans["op2"])
        self.assertEqual(len(plans["op6"]["groups"]), 8)
        changed = deepcopy(manifest)
        next(iter(changed["kernels"].values()))["copies"]["op2"]["load_addresses"][0] = "wrong"
        metadata, plans = self.bind(encode(changed))
        self.assertIn("reason", plans["op2"])
        self.assertNotEqual(self.compiler.metadata["cache_key"], metadata["cache_key"])

    def test_unproven_ordering_and_control_flow(self):
        lines, spec = synthetic(1)
        for instruction in ("s.wait vldcnt(1)", "s.wait vldcnt(0), tsmcnt(0)", "s.cbr.az emsk, BB0_2",
                            "vmem.spill.b32 vreg0", "v.mov.b32 vreg0, vreg7", "mystery", "vmem.ld.tsm.b32"):
            with self.subTest(instruction=instruction), self.assertRaises(ValueError):
                parse_schedule([lines[0], instruction, *lines[1:]], spec)
        with self.assertRaises(ValueError):
            parse_schedule([lines[0], *lines[2:]], spec)

    def test_tail_repeated_bytes_and_partial_report(self):
        plan = small_plan(1)
        for key, value in (("repeat", 2), ("logical_bytes", 4095), ("ranges", [[0, 2048], [0, 2048]])):
            ops = copy_ops()
            ops[0][key] = value
            with self.assertRaises(ValueError):
                lower_copy_waits(ops, plan)
        site = dict(origin="copy", kind="sync", zero_fill_elements=0)
        ops = copy_ops()
        doc = dict(grid=[2, 1, 1], analysis={}, phases=[dict(iterations=3, regions=[dict(id="r", template="t")])],
                   templates=[dict(id="t", operations=ops, evidence="IR")])
        tail = deepcopy(doc)
        tail["templates"][0]["operations"][1]["bytes"] += 16
        for item in (doc, tail):
            calibrate(item, {"r": site}, {"mode": "pasm"}, {"copy": plan})
        self.assertEqual(tail["templates"][0]["operations"][1]["bytes"], 4112)
        records = [obj["analysis"]["copy_calibration"]["origins"]["copy"] for obj in (doc, tail)]
        result = summarize({"mode": "pasm"}, records)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["covered_bytes"], 4096 * 6)
        self.assertEqual(result["sync_bytes"], 4096 * 12)
        self.assertEqual(result["calibrated_origins"], 0)


if __name__ == "__main__":
    unittest.main()
