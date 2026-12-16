"""Regression checks for machine-code evidence and intervening accumulator reads."""
from copy import deepcopy
import hashlib
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from gtsim_accumulator_overwrite import apply_accumulator_overwrites


class AccumulatorOverwrite(unittest.TestCase):
    def setUp(self):
        self.pasm = (b" 0010: 00 v.mm.f32.f16.m16n16k16 vreg[8:15], vreg[0:3], vreg[4:7]\n"
                     b" 0018: 00 v.mma.f32.f16.m16n16k16 vreg[8:15], vreg[0:3], vreg[4:7], vreg[8:15]\n")
        self.evidence = dict(bundle_sha256="sample", pasm_sha256=hashlib.sha256(self.pasm).hexdigest(),
                             ranges={"gemm": ["10","18"]})
        fill = dict(id="f", kind="vector", op="fill", dtype="float32", elements=256)
        self.doc = {
            "analysis": {"bundle_sha256": "sample", "region_origins": {"init":"clear", "consumer":"gemm"},
                         "implementation":{"operations":{"gemm":{"matrix_pipeline":{"mma_per_warp":2,"warps":1}}}}},
            "templates": [dict(id="fill",execution="dag",chunks=1,operations=[fill]),
                          dict(id="cube",execution="pipeline",operations=[],steady_operations=[{"kind":"cube"}])],
            "allocations":{"reg":{"storage":"register"}},
            "views":{"v":{"allocation":"reg","ranges":[[0,1024]]}},
            "lanes":1, "phases":[{"iterations":1,"regions":[
                dict(id="init", template="fill", reads=[], writes=["v"], depends=[]),
                dict(id="consumer", template="cube", reads=["v"], writes=["v"],
                     depends=[dict(region="init",distance=0)])]}],
        }

    def test_eliminate_service_keep_dependency(self):
        edges = deepcopy(self.doc["phases"][0]["regions"])
        self.assertEqual(apply_accumulator_overwrites(self.doc,self.evidence,self.pasm),
                         [["init","consumer","gemm"]])
        self.assertEqual(self.doc["templates"][0]["operations"][0]["cycles"],0)
        self.assertEqual(edges,self.doc["phases"][0]["regions"])

    def test_keep_fill_when_an_alias_is_read_first(self):
        self.doc["views"]["alias"] = dict(allocation="reg",ranges=[[0,4]])
        self.doc["analysis"]["region_origins"]["reader"] = "read"
        self.doc["phases"][0]["regions"].insert(1,dict(id="reader",template="cube",reads=["alias"],
                                                      writes=[],depends=[dict(region="init",distance=0)]))
        self.assertFalse(apply_accumulator_overwrites(self.doc,self.evidence,self.pasm))
        self.assertEqual(self.doc["templates"][0]["operations"][0]["op"],"fill")

    def test_reject_matrix_that_reads_initial_accumulator(self):
        pasm=self.pasm.replace(b"v.mm.",b"v.mma.",1).replace(b"vreg[4:7]\n",b"vreg[4:7], vreg[8:15]\n",1)
        self.evidence["pasm_sha256"] = hashlib.sha256(pasm).hexdigest()
        with self.assertRaisesRegex(ValueError,"read before"):
            apply_accumulator_overwrites(self.doc,self.evidence,pasm)

    def test_require_matching_artifacts(self):
        with self.assertRaisesRegex(ValueError,"does not match"):
            apply_accumulator_overwrites(self.doc,self.evidence,self.pasm+b"\n")


if __name__ == "__main__":
    unittest.main()
