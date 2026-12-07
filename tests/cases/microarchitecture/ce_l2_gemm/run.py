"""Ordinary GEMM: real matrix addresses, fixed CTA placement, CE L2 capacity sweep."""
import argparse
from copy import deepcopy
import hashlib
import gzip
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
from gtsim_region_model import Profile, Program
from gtsim_region_runtime import Simulator
from gtsim_region_native import cache_factory


def build(m=4096, n=4096, k=4096, bm=128, bn=128, bk=32, layout="row-major", operand_pipeline=False, stages=2, register_stages=None, ordered_reads=False, split_copy=False):
    if stages < 2 or any(x <= 0 for x in (m, n, k, bm, bn, bk)) or m % bm or n % bn or k % (stages*bk):
        raise ValueError("positive dimensions, divisible M/N tiles and complete pipeline periods required")
    register_stages = stages if register_stages is None else register_stages
    if not 1 <= register_stages <= stages or stages % register_stages:
        raise ValueError("register stages must divide TSM stages")
    if ordered_reads and not operand_pipeline:
        raise ValueError("ordered reads require the explicit operand pipeline")
    doc = json.loads((ROOT / "workloads/regions/gemm4096.json").read_text())
    doc.update(schema="gtsim.region.v2", memory_model="effective-byte-hierarchy",
               request_quantum_bytes=16384, grid=[n // bn, m // bm, 1],
               provenance="Handwritten non-split-K GEMM; FP16 A[M,K], B[K,N]; FP32 C[M,N].")
    doc["assumptions"] = [
        "Row-major real matrix addresses; input tiles are NOT duplicated per CTA. Effective-byte traffic, no cache-line rounding.",
        "Global reads enter CE L2 (modeled AIU path), then write TSM; same path in all capacity scenarios.",
        "Two TSM slots; next load overlaps current multiply subject to slot release and accumulator dependencies.",
        "TSM read and Cube are sequential within each K tile; this is a fixed conservative tile boundary, not compiler-derived scheduling.",
        "No split-K, atomic, quantization, scale, or output cast. Register budget is explicit, not a compiler report.",
        "Cold caches per run. CTA placement is supplied by the experiment runner and is identical across capacities.",
    ]
    ab_bytes, c_bytes = 2 * bk * (bm + bn), 4 * bm * bn
    doc["cta"].update(register_bytes=c_bytes + 16384, tsm_bytes=stages * ab_bytes,
                      source=f"FP32 accumulator plus fixed 16 KiB register allowance; {stages} FP16 A/B slots")
    doc["assumptions"][2] = f"{stages} TSM slots; prefetch overlaps multiply subject to slot release and accumulator dependencies."
    def alloc(storage, size, slots=1):
        return dict(storage=storage, bytes=size, slots=slots, lane_stride=0)
    doc["allocations"] = dict(A=alloc("global", m*k*2), B=alloc("global", k*n*2),
                              C=alloc("global", m*n*4), ab=alloc("tsm", ab_bytes, 2), acc=alloc("register", c_bytes))
    if operand_pipeline:
        # Explicit register operand slots allow read(k+1) during Cube(k).
        # Charge their full FP16 size in addition to the accumulator/allowance.
        doc["cta"]["register_bytes"] += register_stages * ab_bytes
        doc["cta"]["source"] += f"; {register_stages} full FP16 register operand tiles"
        doc["allocations"]["operands"] = alloc("register", register_stages * ab_bytes)
        doc["assumptions"][3] = "Explicit register prefetch: read(k+1) may overlap Cube(k); each Cube waits for its operands and previous accumulator. All TSM bytes remain charged."
    ar = [[r*k*2, r*k*2 + bk*2] for r in range(bm)]
    br = [[r*n*2, r*n*2 + bn*2] for r in range(bk)]
    cr = [[r*n*4, r*n*4 + bn*4] for r in range(bm)]
    shifts = dict(A=[0,bm*k*2,0,bk*2,0], B=[bn*2,0,0,bk*n*2,0], C=[bn*4,bm*n*4,0,0,0])
    if layout == "tile-major":
        ar,br,cr = [[0,bm*bk*2]],[[0,bk*bn*2]],[[0,c_bytes]]
        shifts = dict(A=[0,bm*k*2,0,bm*bk*2,0], B=[bn*k*2,0,0,bk*bn*2,0],
                      C=[c_bytes,(n//bn)*c_bytes,0,0,0])
        doc["provenance"] = "Handwritten non-split-K GEMM; unique tile-major FP16 A/B and FP32 C; no duplicated per-CTA inputs."
        doc["assumptions"][0] = "Inputs and output are already stored tile-major; layout conversion cost excluded. Same shared tiles retain identical addresses across CTAs."
    elif layout != "row-major":
        raise ValueError("unknown matrix layout")
    doc["views"] = {
        name:dict(allocation=name, offset=0, shape=shape, dtype=dtype, ranges=ranges, shift=shifts[name])
        for name,shape,dtype,ranges in (("A",[bm,bk],"float16",ar),("B",[bk,bn],"float16",br),("C",[bm,bn],"float32",cr))
    }
    doc["views"].update(ab=dict(allocation="ab",offset=0,shape=[ab_bytes//2],dtype="float16"),
                         acc=dict(allocation="acc",offset=0,shape=[bm,bn],dtype="float32"))
    def mem(name, access, ranges, path):
        return dict(id=name.lower(),kind="memory",access=access,allocation=name,ranges=ranges,shift=shifts[name],path=path)
    init, fetch, multiply, store = doc["templates"]
    init["operations"][0]["elements"] = bm*bn
    fetch.update(evidence="Real A/B ranges, independent reads through L2; publish only after TSM write",
                 operations=[mem("A","read",ar,"l2"),mem("B","read",br,"l2"),
                             dict(id="tsm",kind="port",port="TSM",bytes=ab_bytes,depends=["a","b"])])
    if split_copy:
        fetch["operations"][2:] = [dict(id="tsm_a",kind="port",port="TSM",bytes=2*bm*bk,depends=["a"]),
                                    dict(id="tsm_b",kind="port",port="TSM",bytes=2*bk*bn,depends=["b"])]
        fetch["evidence"] = "A and B publish to disjoint TSM subranges independently; region completes after both writes"
    multiply["operations"][0]["bytes"] = ab_bytes
    multiply["operations"][1]["mnk"] = [bm,bn,bk]
    store.update(view="C",evidence="Write the unique FP32 output tile once; final dirty LLC drain is handled by simulator",
                 operations=[mem("C","write",cr,"kvd")])
    # v2 uses affine addresses, not v1's implicit modulo slot addressing.
    # Express an exact pipeline period with explicit, separately protected slots.
    doc["allocations"]["ab"].update(bytes=stages*ab_bytes,slots=1)
    templates=[init]
    regions=[]
    def edge(region,distance,view,reason):
        e=dict(region=region,distance=distance,lanes="same",view=view,event="complete",reason=reason)
        if distance: e["initial"]="ready"
        return e
    for slot in range(stages):
        ab=f"ab{slot}"
        doc["views"][ab]=dict(allocation="ab",offset=slot*ab_bytes,shape=[ab_bytes//2],dtype="float16")
        load=deepcopy(fetch); load.update(id=f"fetch{slot}",view=ab)
        for name in ("A","B"):
            view=deepcopy(doc["views"][name])
            delta=slot*shifts[name][3]
            view["ranges"]=[[lo+delta,hi+delta] for lo,hi in view["ranges"]]
            view["shift"][3]*=stages
            doc["views"][f"{name}{slot}"]=view
            op=load["operations"][0 if name=="A" else 1]
            op.update(ranges=view["ranges"],shift=view["shift"])
        mma=deepcopy(multiply); mma["id"]=f"multiply{slot}"
        templates.extend([load,mma])
        release = f"read{slot}" if operand_pipeline else f"mma{slot}"
        reuse=[edge(release,1,ab,"release the same TSM slot before reuse")] if k//(stages*bk)>1 else []
        feedback=([edge(f"mma{stages-1}",1,"acc","previous period accumulated")] if k//(stages*bk)>1 else []) if slot==0 else [edge(f"mma{slot-1}",0,"acc","previous K tile accumulated")]
        regions.extend([
            dict(id=f"load{slot}",template=load["id"],reads=[f"A{slot}",f"B{slot}"],writes=[ab],depends=reuse),
            dict(id=f"mma{slot}",template=mma["id"],reads=[ab,"acc"],writes=["acc"],
                 depends=[edge(f"load{slot}",0,ab,"current operands ready"),*feedback])])
        if operand_pipeline:
            operand = f"operands{slot}"
            doc["views"][operand] = dict(allocation="operands", offset=(slot%register_stages)*ab_bytes,
                                         shape=[ab_bytes//2], dtype="float16")
            read = dict(id=f"read{slot}", view=operand, chunks=1, execution="dag",
                        evidence="Prefetch next operands into a separate register slot; retain complete TSM service and arrival latency",
                        operations=[deepcopy(mma["operations"][0])])
            templates.append(read)
            mma["operations"] = [mma["operations"][1]]
            mma["operations"][0].pop("depends", None)
            mma["evidence"] = "Cube consumes ready register operands; accumulator feedback retained"
            regions[-1]["reads"] = [operand,"acc"]
            regions[-1]["depends"] = [edge(f"read{slot}",0,operand,"register operands ready"),*feedback]
            previous = (slot-register_stages) % stages
            distance = int(slot < register_stages)
            slot_free = [edge(f"mma{previous}",distance,operand,"previous consumer releases register slot")] if not distance or k//(stages*bk)>1 else []
            if ordered_reads and (slot or k//(stages*bk)>1):
                slot_free.append(edge(f"read{(slot-1)%stages}",int(slot==0),ab,"software ordered operand prefetch"))
            regions.insert(len(regions)-1, dict(id=f"read{slot}",template=read["id"],reads=[ab],writes=[operand],
                          depends=[edge(f"load{slot}",0,ab,"TSM operands ready"),*slot_free]))
    doc["templates"]=[*templates,store]
    loop=doc["phases"][1]
    loop.update(iterations=k//(stages*bk),window_kind="software",regions=regions)
    doc["phases"][2]["regions"][0]["writes"]=["C"]
    return doc


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--shape",type=int,nargs=3,default=[4096]*3)
    parser.add_argument("--tile",type=int,nargs=3,default=[128,128,32],metavar=("BM","BN","BK"))
    parser.add_argument("--operand-pipeline",action="store_true",help="explicit register prefetch, with full capacity and TSM service accounting")
    parser.add_argument("--stages",type=int,default=2)
    parser.add_argument("--register-stages",type=int,help="defaults to TSM stage count; must divide it")
    parser.add_argument("--ordered-reads",action="store_true")
    parser.add_argument("--split-copy",action="store_true")
    parser.add_argument("--trace-cta",type=int,action="append",help="save compressed service trace for selected CTAs")
    parser.add_argument("--cta-order",choices=["row-major","column-major","grouped-2x2"],default="row-major")
    parser.add_argument("--layout",choices=["row-major","tile-major"],default="row-major")
    parser.add_argument("--capacities-kib",type=int,nargs="+",default=[128,256,512,1024,1536,2048,4096])
    parser.add_argument("--profile",type=Path,default=ROOT/"configs/ppu15/device.cfg")
    parser.add_argument("--cache-library",type=Path)
    parser.add_argument("--source-commit",help="explicit revision for running a Windows worktree from WSL")
    parser.add_argument("--validate-only",action="store_true")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    doc=build(*args.shape,*args.tile,layout=args.layout,operand_pipeline=args.operand_pipeline,stages=args.stages,register_stages=args.register_stages,ordered_reads=args.ordered_reads,split_copy=args.split_copy)
    raw=json.dumps(doc,indent=2)+"\n"
    (args.output/"gemm.region.json").write_text(raw)
    base=args.profile.read_text()
    hw=Profile(args.profile,model="basic")
    program=Program(doc,hw)
    if program.register_budget["capped"]:
        raise ValueError("experiment disallows register overcommit; choose a smaller tile or fewer stages")
    expected=program.summary()
    # x enumerates N tiles: neighboring CU IDs initially share A tiles.
    # Each CU keeps an independent FIFO and receives the same CTA IDs in every run.
    nx,ny,_=doc["grid"]
    order=list(range(program.ctas))
    if args.cta_order=="column-major":
        order.sort(key=lambda i:(i%nx,i//nx))
    elif args.cta_order=="grouped-2x2":
        order.sort(key=lambda i:((i//nx)//2,(i%nx)//2,(i//nx)%2,(i%nx)%2))
    placement=[0]*program.ctas
    for rank,cta in enumerate(order):
        placement[cta]=rank % hw.count("cu_count")
    (args.output/"placement.json").write_text(json.dumps(placement)+"\n")
    manifest=dict(device_name=hw.values.get("name",args.profile.parent.name),
                  shape=args.shape,tile=args.tile,stages=args.stages,register_stages=args.register_stages or args.stages,operand_pipeline=args.operand_pipeline,ordered_reads=args.ordered_reads,split_copy=args.split_copy,resident_ctas_per_cu=program.residency,layout=args.layout,input_sha256=hashlib.sha256(raw.encode()).hexdigest(),
                  source_commit=args.source_commit or subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in [Path(__file__).resolve(),*sorted((ROOT/"scripts").glob("gtsim_region*.py")),ROOT/"src/region_cache.cpp"]},
                  placement=f"{args.cta_order} rank modulo CU count; independent CTA-ID FIFO per CU",accounting=expected,
                  base_profile_sha256=hw.sha256,model="basic",records=[])
    (args.output/"base.cfg").write_text(base)
    (args.output/"summary.json").write_text(json.dumps(manifest,indent=2)+"\n")
    if args.validate_only:
        print(json.dumps(expected,indent=2)); return
    factory=cache_factory(args.cache_library) if args.cache_library else None
    for kib in args.capacities_kib:
        if kib<0: raise ValueError("capacity cannot be negative; zero bypasses the CE L2 cache")
        path=args.output/f"l2_{kib}KiB.cfg"
        lines=[f"local_cache_bytes={kib*1024}" if line.startswith("local_cache_bytes=") else line for line in base.splitlines()]
        path.write_text("\n".join(lines)+"\n")
        profile=Profile(path,model="basic")
        changed={key:value for key,value in profile.values.items() if hw.values.get(key)!=value}
        assert changed==({"local_cache_bytes":str(kib*1024)} if kib*1024!=hw.count("local_cache_bytes") else {})
        begin=perf_counter()
        def progress(completed,cycles,events):
            if completed % 64 == 0 or completed == program.ctas:
                status=dict(completed_ctas=completed,total_ctas=program.ctas,cycles=cycles,
                            events=events,host_seconds=perf_counter()-begin)
                (args.output/f"l2_{kib}KiB.progress.json").write_text(json.dumps(status)+"\n")
        trace=gzip.open(args.output/f"l2_{kib}KiB.trace.jsonl.gz","wt",encoding="utf-8") if args.trace_cta else None
        try:
            sim=Simulator(Program(doc,profile),cache_factory=factory,cta_placement=placement,progress=progress,
                          trace=(lambda event: trace.write(json.dumps(event)+"\n")) if trace else None,trace_ctas=args.trace_cta)
            result=sim.run()
        finally:
            if trace: trace.close()
        elapsed=perf_counter()-begin
        assert sim.admitted_placement==dict(enumerate(placement)), "actual CTA mapping changed"
        m,n,k=args.shape
        work=result["accounting"]["work"]
        assert work["useful_flops"] == 2*m*n*k
        bm,bn,bk=args.tile
        assert work["requested_bytes:read"] == (m//bm)*(n//bn)*(k//bk)*2*bk*(bm+bn)
        assert work["requested_bytes:write"] == m*n*4
        assert result["memory_stats"]["completed_bytes"] == work["requested_bytes:read"]+work["requested_bytes:write"]
        stats=result["memory_stats"]
        if kib == 0:
            assert not any(key[0] == "L2" for key in sim.memory.caches)
            assert not any(key.startswith("L2:") or key.startswith("bytes:L2") for key in stats)
            assert not any(key.endswith((":L2",":L2_WRITE")) for key in result["physical_service_cycles"])
        hit,miss=stats.get("L2:hit_bytes",0),stats.get("L2:miss_bytes",0)
        cube_cycles=sum(v for key,v in result["physical_service_cycles"].items() if key.endswith(":CUBE"))
        record=dict(l2_kib=kib,l2_enabled=kib>0,microseconds=result["microseconds"],cube_utilization=cube_cycles/(result["cycles"]*hw.count("cu_count")),
                    l2_read_hit_rate=hit/(hit+miss) if hit+miss else None,llc_read_bytes=stats.get("bytes:LLC:read",0),
                    hbm_read_bytes=stats.get("bytes:HBM:read",0),host_seconds=elapsed,actual_placement_verified=True)
        result.update(experiment=record,profile_overrides=changed)
        (args.output/f"l2_{kib}KiB.report.json").write_text(json.dumps(result,indent=2)+"\n")
        manifest["records"].append(record)
        (args.output/"summary.json").write_text(json.dumps(manifest,indent=2)+"\n")
        print(json.dumps(record),flush=True)


if __name__=="__main__": main()
