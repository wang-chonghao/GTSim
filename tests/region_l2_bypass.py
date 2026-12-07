"""Zero L2 removes the cache stage, not CE fabric or CU-local storage."""
import sys
import unittest
from pathlib import Path

NATIVE = Path(sys.argv.pop(1)).resolve() if len(sys.argv)>1 else None
sys.path.insert(0,str(Path(__file__).resolve().parent))
from region_model import Profile, Program, Simulator, ROOT
from region_memory import memory_program
from gtsim_region_native import cache_factory
from gtsim_region_parameters import describe


def run_case(path="l2", access="read", repeat=2, native=False, **overrides):
    doc=memory_program(size=1024,access=access,repeat=repeat)
    doc["templates"][0]["operations"][0]["path"]=path
    hw=Profile(ROOT/"configs/ppu15/device.cfg",model="basic")
    hw.values.update(local_cache_bytes="0",**{k:str(v) for k,v in overrides.items()})
    sim=Simulator(Program(doc,hw),cache_factory=cache_factory(NATIVE) if native else None)
    return sim,sim.run()


class L2BypassTests(unittest.TestCase):
    def assert_bypassed(self,sim,result):
        self.assertFalse(any(key[0]=="L2" for key in sim.memory.caches))
        self.assertFalse(any(key.startswith(("L2:","bytes:L2")) for key in result["memory_stats"]))
        self.assertFalse(any(key.endswith((":L2",":L2_WRITE")) for key in result["physical_service_cycles"]))

    def test_read_reuses_llc_without_l2_lookup_fill_or_service(self):
        sim,r=run_case()
        self.assert_bypassed(sim,r)
        self.assertEqual(r["memory_stats"]["bytes:LLC:read"],2048)
        self.assertEqual(r["memory_stats"]["bytes:HBM:read"],1024)
        self.assertEqual(r["memory_stats"]["LLC:hit_bytes"],1024)

    def test_kvd_is_retained(self):
        sim,r=run_case(path="kvd")
        self.assert_bypassed(sim,r)
        self.assertEqual(r["memory_stats"]["KVD:hit_bytes"],1024)
        self.assertEqual(r["memory_stats"]["bytes:LLC:read"],1024)

    def test_store_retains_llc_and_final_hbm_writeback(self):
        sim,r=run_case(path="kvd",access="write",repeat=1)
        self.assert_bypassed(sim,r)
        self.assertEqual(r["memory_stats"]["bytes:KVD:write"],1024)
        self.assertEqual(r["memory_stats"]["bytes:LLC:write"],1024)
        self.assertEqual(r["memory_stats"]["final_writeback_bytes"],1024)
        rate=sim.program.profile.rate("dram_bandwidth_gbps")*1000/sim.program.profile.rate("core_frequency_mhz")
        self.assertAlmostEqual(r["physical_service_cycles"]["device:HBM"],1024/rate)
        self.assertEqual(r["memory_stats"].get("bytes:HBM:read",0),0)

    def test_disabled_sram_parameters_do_not_charge_cost(self):
        _,baseline=run_case()
        sim,r=run_case(local_cache_bytes_per_cycle=1,local_cache_write_bytes_per_cycle=1,
                       local_cache_latency_cycles=999999)
        self.assertEqual(r["cycles"],baseline["cycles"])
        self.assertEqual(sim.program.profile.port("L2"),([],0))
        self.assertEqual(sim.program.profile.port("L2_WRITE"),([],0))
        metadata=describe(sim.program.profile)
        self.assertEqual(metadata["capacities"]["L2"]["value"],0)
        self.assertFalse(metadata["paths"]["L2"]["enabled"])
        self.assertTrue(metadata["paths"]["CE_RETURN"]["enabled"])

    def test_ce_fabric_return_cap_is_retained(self):
        _,baseline=run_case()
        _,slower=run_case(local_cache_fabric_read_bytes_per_cycle=128)
        self.assertAlmostEqual(slower["cycles"]-baseline["cycles"],2048*(1/128-1/256))

    def test_negative_capacity_rejected(self):
        doc=memory_program()
        hw=Profile(ROOT/"configs/ppu15/device.cfg")
        hw.values["local_cache_bytes"]="-1"
        with self.assertRaises(ValueError): Simulator(Program(doc,hw))

    @unittest.skipUnless(NATIVE,"native cache library not supplied")
    def test_native_and_python_bypass_agree(self):
        for path in ("l2","kvd"):
            for access in ("read","write","atomic_add"):
                with self.subTest(path=path,access=access):
                    _,a=run_case(path=path,access=access)
                    _,b=run_case(path=path,access=access,native=True)
                    for key in ("cycles","memory_stats","physical_service_cycles"):
                        self.assertEqual(a[key],b[key],key)


if __name__=="__main__": unittest.main()
