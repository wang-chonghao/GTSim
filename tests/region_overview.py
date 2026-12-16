"""Differential tests for dependency sweeps, view reuse and Markdown export."""
from copy import deepcopy
from pathlib import Path
import random
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from region_bundle_coverage import load
from gtsim_region_model import Program, Profile, default_profile
from gtsim_region_overview import render, compact_ids, dependencies
from gtsim_region_pipeline import chunk_conflicts, conflicts
from gtsim_region_runtime import Simulator
from gtsim_region_tile import TileExtractor, compile_bundle


class TileConstruction(unittest.TestCase):
    def test_interval_proof_matches_translated_pairwise_oracle(self):
        rng = random.Random(581)
        for trial in range(200):
            doc = {"views": {}}

            def samples():
                result = []
                for i in range(10):
                    sample = dict(reads=[], writes=[])
                    for mode in sample:
                        for _ in range(rng.randrange(3)):
                            name = str(len(doc["views"]))
                            base = (i if trial % 3 else rng.randrange(10)) * 8
                            offset = rng.choice([0, 4])
                            start = base + offset
                            step = rng.choice([0, 4]) if trial % 11 == 0 else 4
                            x = rng.randrange(2) if trial % 13 == 0 else 0
                            doc["views"][name] = dict(allocation=rng.choice(["a", "b"]),
                                offset=start, dtype="uint8", shape=[4], shift=[x,0,0,step,0],
                                ranges=[[start,start+1],[start+2,start+4]])
                            sample[mode].append(name)
                    result.append(sample)
                return result

            left = samples()
            for right in (left, samples()):
                old = any(conflicts(doc, a, b, iterations=3) for i, a in enumerate(left)
                          for j, b in enumerate(right) if i != j)
                self.assertEqual(chunk_conflicts(doc, left, right, 3), old, trial)

    def test_complete_and_chunk_domains_match_fresh_evaluation(self):
        profile = Profile(default_profile(), "calibrated")
        original = TileExtractor.sample_contexts
        def fresh(extractor, ref, environments, contexts):
            return original(extractor, ref, environments, extractor.contexts(environments))

        for name, inputs in [("indexed_loop", {"I": [1, 2]}), ("masked", None),
                             ("act_fp4_qdq", None), ("act_fp8", None), ("bound_parallel", None)]:
            with self.subTest(name=name):
                bundle = load(name)
                optimized = compile_bundle(bundle, profile, inputs)
                with patch.object(TileExtractor, "sample_contexts", fresh), patch.object(
                    TileExtractor, "index_view",
                    lambda obj, ref, d, env, ptr, index: obj.buffer_access(d, [env])[0]
                ):
                    reference = compile_bundle(bundle, profile, inputs)
                    self.assertEqual(reference, optimized)
                    ref_program = Program(reference, profile)
                    expected = Simulator(ref_program).run()
                program = Program(optimized, profile)
                actual = Simulator(program).run()
                self.assertEqual(expected, actual)

    def test_overview_read_only(self):
        profile = Profile(default_profile(), "calibrated")
        for case in ("masked", "act_fp8"):
            doc = compile_bundle(load(case), profile)
            program = Program(doc, profile)
            program.summary()
            before = deepcopy(doc)
            overview = render(program)
            self.assertIn("Grid", overview)
            self.assertIn("CTA 0" if case == "masked" else "GM ", overview)
            self.assertEqual(before, doc)

    def test_distinguish_internal_and_external_dependencies(self):
        def parent(name):
            return dict(region=name, event="complete", lanes="same", distance=0)
        parents = dependencies([dict(id="r1", depends=[parent("r0")]),
                                dict(id="r2", depends=[parent("r0"), parent("r1")])])
        self.assertEqual(parents, "r0 · 组内 r1")

    def test_parent_ids_keep_holes_and_distances(self):
        self.assertEqual(compact_ids(["r1","r2","r4"]), "r1…r2, r4")
        self.assertEqual(compact_ids(["r01","r02"]), "r01, r02")
        edges = [dict(region="r"+str(n), event="complete", lanes="same", distance=d)
                 for n,d in [(10,0),(9,0),(11,1)]]
        self.assertEqual(dependencies([dict(depends=edges)]), "r9…r10 · r11 [i−1]")


if __name__ == "__main__":
    unittest.main()
