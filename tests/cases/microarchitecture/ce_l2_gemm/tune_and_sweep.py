"""Tune complete GEMM implementations, freeze the winner, then sweep L2 capacity."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

# Full 4096^3 FP16 GEMM. All candidates keep row-major addresses and FP32 C.
# Exact-divisor M/N tiles must fit the accumulator plus operand buffers. Among
# these, 256x256 maximizes arithmetic intensity at the largest legal area.
CANDIDATES=[
    dict(name="carry-ppu15-k16-s8r8",tile=[256,256,16],stages=8,register_stages=8),
    dict(name="k32-s4r4",tile=[256,256,32],stages=4,register_stages=4),
    dict(name="k64-s2r2",tile=[256,256,64],stages=2,register_stages=2),
    dict(name="k64-s4r2",tile=[256,256,64],stages=4,register_stages=2),
    dict(name="k128-s2r1",tile=[256,256,128],stages=2,register_stages=1),
    dict(name="k64-s4r1",tile=[256,256,64],stages=4,register_stages=1),
    dict(name="k32-s4r2-ordered",tile=[256,256,32],stages=4,register_stages=2,ordered_reads=True),
    dict(name="k32-s4r4-grouped",tile=[256,256,32],stages=4,register_stages=4,cta_order="grouped-2x2"),
]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache-library",type=Path)
    parser.add_argument("--source-commit")
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--capacities-kib",type=int,nargs="+",default=[0,16,64,128,256,512,1024,1536,2048,4096])
    parser.add_argument("--validate-only",action="store_true")
    args=parser.parse_args()
    if args.workers<1 or any(k<0 for k in args.capacities_kib) or len(set(args.capacities_kib))!=len(args.capacities_kib):
        parser.error("positive workers and distinct nonnegative capacities required")
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from run import build,Program,Profile
    hw=Profile(args.profile,model="basic")
    default_kib=hw.count("local_cache_bytes")//1024
    validated=[]
    for candidate in CANDIDATES:
        program=Program(build(bm=candidate['tile'][0],bn=candidate['tile'][1],bk=candidate['tile'][2],
                              operand_pipeline=True,stages=candidate['stages'],register_stages=candidate['register_stages'],
                              ordered_reads=candidate.get('ordered_reads',False)),hw)
        if program.register_budget['capped']:raise ValueError(f"register overcommit: {candidate['name']}")
        validated.append(dict(**candidate,register_bytes=program.cta['register_bytes'],tsm_bytes=program.cta['tsm_bytes'],
                              resident_ctas=program.residency))
    if args.validate_only:
        print(json.dumps(validated,indent=2));return
    if args.output.exists():raise ValueError("choose a fresh output directory")
    args.output.mkdir(parents=True)
    (args.output/'candidates.json').write_text(json.dumps(validated,indent=2)+'\n')
    start=perf_counter()
    def execute(candidate,kib,dest):
        dest.mkdir(parents=True)
        command=[sys.executable,str(Path(__file__).with_name('run.py')),'--output',str(dest),'--profile',str(args.profile),
                 '--tile',*map(str,candidate['tile']),'--stages',str(candidate['stages']),
                 '--register-stages',str(candidate['register_stages']),'--operand-pipeline','--capacities-kib',str(kib)]
        if candidate.get('ordered_reads'):command+=['--ordered-reads']
        if candidate.get('cta_order'):command+=['--cta-order',candidate['cta_order']]
        if args.cache_library:command+=['--cache-library',str(args.cache_library)]
        if args.source_commit:command+=['--source-commit',args.source_commit]
        with (dest/'run.log').open('w',encoding='utf-8') as log:
            status=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT).returncode
        if status:raise RuntimeError(f"failed: {dest}; inspect run.log")
        summary=json.loads((dest/'summary.json').read_text())
        record=summary['records'][0]
        print(json.dumps(dict(case=dest.name,capacity_kib=kib,microseconds=record['microseconds'],
                              cube_busy=record['cube_utilization'],wall_seconds=perf_counter()-start)),flush=True)
        return dict(candidate=candidate,directory=str(dest),record=record,input_sha256=summary['input_sha256'],
                    profile_sha256=summary['base_profile_sha256'])
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        tuning=list(pool.map(lambda c:execute(c,default_kib,args.output/'tuning'/c['name']),CANDIDATES))
    winner=min(tuning,key=lambda item:item['record']['microseconds'])
    selection=dict(profile=str(args.profile),default_l2_kib=default_kib,winner=winner,tuning=tuning,
                   scope="Measured minimum among these complete exact-divisor tile candidates; not a global optimality proof",
                   tuning_wall_seconds=perf_counter()-start)
    (args.output/'selection.json').write_text(json.dumps(selection,indent=2)+'\n')
    print('FROZEN WINNER '+winner['candidate']['name'],flush=True)
    capacities=[k for k in args.capacities_kib if k!=default_kib]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        sweep=list(pool.map(lambda k:execute(winner['candidate'],k,args.output/'sweep'/f'capacity-{k}'),capacities))
    if default_kib in args.capacities_kib:sweep.append(winner)
    assert all(r['input_sha256']==winner['input_sha256'] and r['profile_sha256']==winner['profile_sha256'] for r in sweep)
    selection.update(sweep=sweep,total_wall_seconds=perf_counter()-start)
    (args.output/'completed.json').write_text(json.dumps(selection,indent=2)+'\n')
    print('COMPLETE '+str(args.output/'completed.json'),flush=True)


if __name__=='__main__':main()
