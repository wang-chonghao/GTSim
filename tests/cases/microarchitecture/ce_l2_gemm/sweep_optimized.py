"""Run fixed optimized GEMM at several L2 capacities; do not tune per capacity."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache-library",type=Path)
    parser.add_argument("--source-commit")
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--capacities-kib",type=int,nargs="+",default=[0,16,64,128,256,512,1024,1536,2048,4096])
    args=parser.parse_args()
    if args.workers<1 or len(set(args.capacities_kib))!=len(args.capacities_kib) or any(k<0 for k in args.capacities_kib):
        parser.error("positive worker count and distinct nonnegative capacities required")
    def run(kib):
        dest=args.output/f"capacity-{kib}"
        dest.mkdir(parents=True,exist_ok=True)
        if (dest/"summary.json").exists():
            raise ValueError(f"choose a fresh output directory; refusing to overwrite {dest}")
        cmd=[sys.executable,str(Path(__file__).with_name("run.py")),"--output",str(dest),
             "--tile","256","256","16","--stages","8","--register-stages","8","--operand-pipeline",
             "--capacities-kib",str(kib)]
        if args.cache_library:cmd += ["--cache-library",str(args.cache_library)]
        if args.source_commit:cmd += ["--source-commit",args.source_commit]
        with (dest/"run.log").open("w",encoding="utf-8") as log:
            result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode:raise RuntimeError(f"capacity {kib} failed; see {dest/'run.log'}")
        print(f"completed {kib} KiB",flush=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(run,args.capacities_kib))


if __name__=="__main__":main()
