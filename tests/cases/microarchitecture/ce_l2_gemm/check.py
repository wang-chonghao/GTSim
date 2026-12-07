"""Check physical address reuse and exact work, independently of timing."""
import unittest
from collections import Counter
from run import build, Program, Profile, Simulator, ROOT


class GeometryTests(unittest.TestCase):
    def test_ordered_prefetch_and_independent_copy_keep_all_service(self):
        hw=Profile(ROOT/"configs/ppu15/device.cfg",model="basic")
        for bk,stages in ((16,8),(32,4)):
            original=build(512,512,256,256,256,bk,operand_pipeline=True,stages=stages)
            changed=build(512,512,256,256,256,bk,operand_pipeline=True,stages=stages,ordered_reads=True,split_copy=True)
            a,b=Program(original,hw).summary(),Program(changed,hw).summary()
            self.assertEqual(a["work"],b["work"])
            self.assertEqual(a["physical_service_cycles"],b["physical_service_cycles"])
            regions={r["id"]:r for r in changed["phases"][1]["regions"]}
            for slot in range(stages):
                self.assertTrue(any(e["region"]==f"read{(slot-1)%stages}" and e["distance"]==int(slot==0)
                                    for e in regions[f"read{slot}"]["depends"]))
            fetch=next(t for t in changed["templates"] if t["id"]=="fetch0")
            self.assertEqual([(o["bytes"],o["depends"]) for o in fetch["operations"] if o["kind"]=="port"],
                             [(2*256*bk,["a"]),(2*bk*256,["b"])])

    def test_full_prefetch_candidate_fits_actual_profile(self):
        hw=Profile(ROOT/"configs/ppu15/device.cfg",model="basic")
        doc=build(4096,4096,4096,256,256,32,operand_pipeline=True,stages=8,register_stages=4)
        program=Program(doc,hw)
        self.assertEqual(doc["cta"]["register_bytes"],400*1024)
        self.assertEqual(doc["cta"]["tsm_bytes"],256*1024)
        self.assertEqual(program.residency,1)
        self.assertFalse(program.register_budget["capped"])
        work=program.summary()["work"]
        self.assertEqual(work["useful_flops"],2*4096**3)
        self.assertEqual(work["bytes:TSM"],2*1024**3)

    def test_decoupled_slots_and_numeric_tile_addresses(self):
        m,n,k,bm,bn,bk=32,48,64,16,16,8
        doc=build(m,n,k,bm,bn,bk,operand_pipeline=True,stages=4,register_stages=2)
        Program(doc,Profile(ROOT/"configs/ppu15/device.cfg",model="basic"))
        regions={r["id"]:r for r in doc["phases"][1]["regions"]}
        for slot in range(4):
            self.assertEqual(doc["views"][f"operands{slot}"]["offset"],slot%2*2*bk*(bm+bn))
            self.assertTrue(any(e["region"]==f"mma{(slot-2)%4}" and e["distance"]==int(slot<2)
                                for e in regions[f"read{slot}"]["depends"]))
        a=[(i*7)%11-5 for i in range(m*k)]
        b=[(i*3)%13-6 for i in range(k*n)]
        result=[0]*(m*n)
        for x in range(n//bn):
            for y in range(m//bm):
                acc=[[0]*bn for _ in range(bm)]
                for it in range(k//(4*bk)):
                    for slot in range(4):
                        operands=[]
                        for name,data in (("A",a),("B",b)):
                            view=doc["views"][f"{name}{slot}"]
                            offset=sum(v*w for v,w in zip(view["shift"],[x,y,0,it,0]))
                            operands.append([data[i//2] for lo,hi in view["ranges"] for i in range(lo+offset,hi+offset,2)])
                        av,bv=operands
                        for r in range(bm):
                            for c in range(bn):
                                acc[r][c]+=sum(av[r*bk+q]*bv[q*bn+c] for q in range(bk))
                cv=doc["views"]["C"]
                offset=x*cv["shift"][0]+y*cv["shift"][1]
                for r,(lo,hi) in enumerate(cv["ranges"]):
                    for c,i in enumerate(range(lo+offset,hi+offset,4)):
                        result[i//4]=acc[r][c]
        expected=[sum(a[r*k+q]*b[q*n+c] for q in range(k)) for r in range(m) for c in range(n)]
        self.assertEqual(result,expected)

    def test_prefetch_preserves_work_and_protects_every_buffer(self):
        hw=Profile(ROOT/"configs/ppu15/device.cfg",model="basic")
        for stages in (2,4):
            doc=build(512,512,256,256,256,32,operand_pipeline=True,stages=stages)
            original=Program(build(512,512,256,256,256,32),hw)
            program=Program(doc,hw)
            self.assertEqual(program.summary()["work"],original.summary()["work"])
            self.assertFalse(program.register_budget["capped"])
            self.assertEqual(doc["cta"]["register_bytes"],256*256*4+16384+stages*32768)
            regions={r["id"]:r for r in doc["phases"][1]["regions"]}
            for slot in range(stages):
                read,load,mma=(regions[f"{kind}{slot}"] for kind in ("read","load","mma"))
                self.assertIn(dict(region=f"read{slot}",distance=1,lanes="same",view=f"ab{slot}",event="complete",reason="release the same TSM slot before reuse",initial="ready"),load["depends"])
                self.assertTrue(any(e["region"]==f"mma{slot}" and e["distance"]==1 for e in read["depends"]))
                previous=f"mma{slot-1}" if slot else f"mma{stages-1}"
                self.assertTrue(any(e["region"]==previous and e["distance"]==int(slot==0) for e in mma["depends"]))
                self.assertEqual(read["reads"],[f"ab{slot}"])
                self.assertEqual(mma["reads"],[f"operands{slot}","acc"])
            # Affine ranges cover every K slab exactly once with any stage count.
            for name,full_rows,full_cols,row_tiles,col_tiles in (("A",512,256,2,2),("B",256,512,2,2)):
                counts=Counter()
                for x in range(col_tiles):
                    for y in range(row_tiles):
                        for it in range(256//(stages*32)):
                            for slot in range(stages):
                                view=doc["views"][f"{name}{slot}"]
                                offset=sum(a*b for a,b in zip(view["shift"],[x,y,0,it,0]))
                                for lo,hi in view["ranges"]:
                                    counts.update(range(lo+offset,hi+offset,2))
                self.assertEqual(counts,Counter({i:2 for i in range(0,full_rows*full_cols*2,2)}))

    def test_non_square_matrix_addresses_and_work(self):
        m,n,k,bm,bn,bk=32,48,32,16,16,8
        doc=build(m,n,k,bm,bn,bk)
        summary=Program(doc,Profile(ROOT/"configs/ppu15/device.cfg",model="basic")).summary()
        counts={name:Counter() for name in "ABC"}
        for x in range(n//bn):
            for y in range(m//bm):
                for it in range(k//(2*bk)):
                    for slot in range(2):
                        for name in "AB":
                            view=doc["views"][f"{name}{slot}"]
                            offset=sum(a*b for a,b in zip(view["shift"],[x,y,0,it,0]))
                            for lo,hi in view["ranges"]:
                                counts[name].update(range(lo+offset,hi+offset,2))
                view=doc["views"]["C"]
                offset=sum(a*b for a,b in zip(view["shift"],[x,y,0,0,0]))
                for lo,hi in view["ranges"]:
                    counts["C"].update(range(lo+offset,hi+offset,4))
        self.assertEqual(counts["A"],Counter({i:n//bn for i in range(0,m*k*2,2)}))
        self.assertEqual(counts["B"],Counter({i:m//bm for i in range(0,k*n*2,2)}))
        self.assertEqual(counts["C"],Counter({i:1 for i in range(0,m*n*4,4)}))
        self.assertEqual(summary["work"]["useful_flops"],2*m*n*k)
        self.assertEqual(summary["work"]["requested_bytes:write"],m*n*4)
        self.assertEqual(summary["work"]["requested_bytes:read"],2*m*n*k*(1/bm+1/bn))
        self.assertNotIn("atomic_updates",summary["work"])

    def test_two_k_tiles_have_no_false_reuse_dependency(self):
        doc=build(128,128,64)
        Program(doc,Profile(ROOT/"configs/ppu15/device.cfg",model="basic")).summary()

    def test_optional_layout_retains_small_case_cache_behavior(self):
        results=[]
        for layout in ("row-major","tile-major"):
            doc=build(256,256,128,layout=layout)
            hw=Profile(ROOT/"configs/ppu15/device.cfg",model="basic")
            hw.values["local_cache_bytes"]="131072"
            results.append(Simulator(Program(doc,hw),cta_placement=[0,1,2,3]).run())
        for key in ("cycles","memory_stats","physical_service_cycles"):
            self.assertEqual(results[0][key],results[1][key],key)


if __name__=="__main__": unittest.main()
