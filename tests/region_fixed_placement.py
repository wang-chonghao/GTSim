"""Fixed assignment must preserve residency and avoid cross-CU head-of-line stalls."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from region_model import example, profile, Program, Simulator


class FixedPlacementTests(unittest.TestCase):
    def program(self):
        doc=example()
        doc["grid"]=[4,1,1]
        hw=profile(cu_count=2,max_blocks_per_cu=1)
        return Program(doc,hw)

    def test_independent_fifo_and_capacity(self):
        events=[]
        sim=Simulator(self.program(),cta_placement=[0,0,1,1],trace=events.append)
        result=sim.run()
        admits=[e for e in events if e["event"]=="cta_admit"]
        self.assertEqual([e["cta"] for e in admits[:2]],[0,2])
        self.assertEqual(admits[0]["cycle"],admits[1]["cycle"])
        self.assertEqual(sim.admitted_placement,{0:0,1:0,2:1,3:1})
        completes={e["cta"]:e["cycle"] for e in events if e["event"]=="cta_complete"}
        for e in admits:
            if e["cta"] in (1,3): self.assertGreaterEqual(e["cycle"],completes[e["cta"]-1])
        self.assertEqual(result["accounting"]["work"],Simulator(self.program()).run()["accounting"]["work"])

    def test_invalid_assignment_rejected(self):
        for mapping in ([0], [0,1,2,0], [0,1,True,0]):
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                Simulator(self.program(),cta_placement=mapping)

    def test_round_robin_equivalence_when_no_queue_wait(self):
        doc=example(); doc["grid"]=[2,1,1]
        program=Program(doc,profile(cu_count=2))
        dynamic=Simulator(program).run()
        fixed=Simulator(program,cta_placement=[0,1]).run()
        self.assertEqual(dynamic["cycles"],fixed["cycles"])
        self.assertEqual(dynamic["physical_service_cycles"],fixed["physical_service_cycles"])


if __name__=="__main__": unittest.main()
