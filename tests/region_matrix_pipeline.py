"""Matrix lowering accounting and tile-level fill/steady/drain regressions."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from gtsim_matrix_pipeline import matrix_schedule, resource_pipeline
from gtsim_region_model import Profile, Program, default_profile
from gtsim_region_runtime import Simulator
from gtsim_region_tile import BundleCompiler
from region_model import example
from region_bundle import load


class MatrixPipelineTests(unittest.TestCase):
    def test_entry_fence_preserves_splitk_fragment_traffic(self):
        compiler = BundleCompiler(load("coverage/gemm_splitk_vec"), Profile(default_profile(), model="basic"))
        schedule = compiler.implementation["operations"]["op3"]["matrix_pipeline"]
        self.assertEqual(schedule["read_bytes"], 32768)
        self.assertEqual(schedule["loads_per_warp"], 16)
        summary = Program(compiler.compile(), compiler.profile).summary()
        self.assertEqual(summary["work"]["bytes:TSM"] + summary["work"]["bytes:MATRIX_TSM_READ"], 6 * 1024**3)
        self.assertEqual(summary["work"]["useful_flops"], 2 * 4096**3)

    def test_interior_storage_fence_is_not_pooled(self):
        compiler = BundleCompiler(load("coverage/gemm_splitk_vec"), Profile(default_profile(), model="basic"))
        ir = compiler.device
        origin = compiler.implementation["operations"]["op3"]
        root = ir.data(origin["device_nodes"][0])["body"]
        moved = False
        for ref in ir.statements(root):
            if ir.kind(ref) != "tirx.SeqStmt":
                continue
            children = ir.data(ir.data(ref)["seq"])
            for child in list(children):
                if ir.kind(child) == "tirx.Evaluate":
                    value = ir.data(child)["value"]
                    if ir.kind(value) == "tirx.Call" and ir.call(value)[0] == "tirx.tvm_storage_sync":
                        children.remove(child)
                        children.append(child)
                        moved = True
                        break
            if moved:
                break
        self.assertTrue(moved)
        with self.assertRaisesRegex(ValueError, "interior/unsupported storage fence"):
            matrix_schedule(ir, root, compiler.implementation["threads"])

    def setUp(self):
        self.profile = Profile(default_profile(), model="basic")

    def test_matrix_rate_is_separate_but_tsm_resource_is_shared(self):
        matrix, ml = self.profile.port("MATRIX_TSM_READ")
        ordinary, ol = self.profile.port("TSM")
        self.assertEqual(matrix, [("cu:TSM", 512)])
        self.assertEqual(ordinary, [("cu:TSM", 256)])
        self.assertEqual(ml, ol)
        # Other profiles keep their prior rate until explicitly calibrated.
        del self.profile.values["matrix_tsm_read_bytes_per_cycle"]
        self.assertEqual(self.profile.port("MATRIX_TSM_READ"), self.profile.port("TSM"))

    def document(self, schedule):
        doc = example()
        doc["grid"] = [1, 1, 1]
        pipeline = resource_pipeline(schedule, 256, 256, 16, "bfloat16", "float32")
        doc["templates"][0].update(chunks=1, **pipeline)
        return doc

    def test_fill_steady_drain_conserve_work_and_overlap(self):
        # 16 warps, each loads four A and four B fragments and issues 16 MMAs.
        schedule = dict(dtype="bfloat16", mnk=[16,16,16], warps=16,
                        read_bytes=65536, first_read_bytes=16384,
                        mma_per_warp=16, drain_mma_per_warp=4,
                        useful_flops=2*256*256*16)
        doc = self.document(schedule)
        program = Program(doc, self.profile)
        result = Simulator(program).run()
        rate = self.profile.rate("matrix_tsm_read_bytes_per_cycle")
        latency = self.profile.latency("shared_latency_cycles")
        peak = float(self.profile.values["tile_peak.cube.bfloat16.float32"].split()[0])
        first = 16384/rate + latency
        steady = max(49152/rate, 12*16*8192/peak)
        drain = 4*16*8192/peak
        self.assertAlmostEqual(result["cycles"], first + steady + drain)
        self.assertLess(result["cycles"], 65536/rate + latency + 256*8192/peak)
        self.assertEqual(program.summary()["work"]["bytes:MATRIX_TSM_READ"], 65536)
        self.assertEqual(program.summary()["work"]["useful_flops"], 2*256*256*16)
        self.assertAlmostEqual(sum(v for k,v in result["physical_service_cycles"].items() if k.endswith(":TSM")),65536/rate)
        self.assertAlmostEqual(sum(v for k,v in result["physical_service_cycles"].items() if k.endswith(":CUBE")),256*8192/peak)

    def test_pipeline_requires_explicit_drain_and_rejects_hidden_dependencies(self):
        doc = example()
        doc["templates"][0].update(chunks=1, execution="pipeline")
        with self.assertRaisesRegex(ValueError, "final consumers"):
            Program(doc,self.profile)
        doc["templates"][0]["drain_operations"] = [dict(id="d",kind="cube",dtype="float16",mnk=[16,16,16],depends=["lost"])]
        with self.assertRaisesRegex(ValueError, "dependency-free"):
            Program(doc,self.profile)

    def test_single_fragment_does_not_claim_overlap(self):
        schedule = dict(dtype="bfloat16",mnk=[16,16,16],warps=1,read_bytes=1024,
                        first_read_bytes=1024,mma_per_warp=1,drain_mma_per_warp=1,
                        useful_flops=8192)
        doc = example()
        doc["grid"] = [1,1,1]
        doc["templates"][0].update(chunks=1,**resource_pipeline(schedule,16,16,16,"bfloat16","float32"))
        result = Simulator(Program(doc,self.profile)).run()
        expected = 1024/self.profile.rate("matrix_tsm_read_bytes_per_cycle") + self.profile.latency("shared_latency_cycles")
        expected += 8192/float(self.profile.values["tile_peak.cube.bfloat16.float32"].split()[0])
        self.assertAlmostEqual(result["cycles"],expected)

    def test_matrix_read_and_other_tsm_work_use_same_budget(self):
        schedule = dict(dtype="bfloat16",mnk=[16,16,16],warps=16,read_bytes=65536,
                        first_read_bytes=16384,mma_per_warp=16,drain_mma_per_warp=4,
                        useful_flops=2*256*256*16)
        doc = self.document(schedule)
        doc["grid"] = [2,1,1]
        result = Simulator(Program(doc,self.profile),cta_placement=[0,0]).run()
        # Both resident CTAs must pay the same CU's full TSM service, rather
        # than obtaining a private steady-stage bandwidth pool.
        service=sum(v for k,v in result["physical_service_cycles"].items() if k.endswith(":TSM"))
        self.assertAlmostEqual(service,2*65536/self.profile.rate("matrix_tsm_read_bytes_per_cycle"))
        self.assertGreaterEqual(result["cycles"],service)
    def test_compiler_fragments_not_unique_tiles(self):
        compiler = BundleCompiler(load("fp4_expert_up_m256"),self.profile)
        schedules = [v["matrix_pipeline"] for v in compiler.implementation["operations"].values() if v["matrix_types"]]
        self.assertTrue(schedules)
        for s in schedules:
            self.assertEqual(s["read_bytes"],10240)
            self.assertEqual(s["read_bytes"],s["loads_per_warp"]*s["warps"]*512)
        doc = compiler.compile()
        self.assertTrue(all(t["drain_operations"] for t in doc["templates"] if t["execution"]=="pipeline"))

    def test_missing_fragment_producer_is_not_a_stream(self):
        compiler = BundleCompiler(load("gemm_aiu_on"),self.profile)
        ir = compiler.device
        origin = next(v for v in compiler.implementation["operations"].values() if v["matrix_types"])
        root = ir.data(origin["device_nodes"][0])["body"]
        # Replace a load destination with the other source pointer. The MMA
        # local operand is now undefined; a seemingly valid byte count is not
        # sufficient evidence for streaming.
        for stmt in ir.statements(root):
            if ir.kind(stmt)=="tirx.Evaluate":
                value=ir.data(stmt)["value"]
                if ir.kind(value)=="tirx.Call":
                    name,args=ir.call(value)
                    if name in ("tl.tix_ldmatrix_swzl","tl.ptx_ldmatrix"):
                        _,pointer=ir.call(args[3])
                        pointer[1]=ir.call(args[2])[1][1]
                        break
        with self.assertRaisesRegex(ValueError,"destination|producer"):
            matrix_schedule(ir,root,compiler.implementation["threads"])


if __name__ == "__main__":
    unittest.main()
