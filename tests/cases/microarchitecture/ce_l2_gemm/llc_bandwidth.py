"""One-factor LLC/Fabric bandwidth experiment on the frozen 80-CU winner."""
import argparse,json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]

def config(path):
    return dict(line.split('=',1) for line in path.read_text().splitlines() if line and not line.startswith('#') and '=' in line)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    control=HERE/'results/ppu17-80cu/runs/tuning/k32-s4r4'
    original=(control/'base.cfg').read_text();reference=config(control/'base.cfg')
    baseline=json.loads((control/'summary.json').read_text())
    keys={'device_cache_bytes_per_cycle','device_cache_write_bytes_per_cycle'}
    def run(rate):
        profile=a.output/f'llc-{rate}.cfg'
        profile.write_text('\n'.join(f'{line.split("=",1)[0]}={rate}' if line.split('=',1)[0] in keys else line for line in original.splitlines())+'\n')
        actual=config(profile);changed={k for k,v in actual.items() if reference[k]!=v}
        assert changed==(keys if rate!=2048 else set())
        dest=a.output/f'rate-{rate}';dest.mkdir()
        command=[sys.executable,str(HERE/'run.py'),'--profile',str(profile),'--output',str(dest),'--tile','256','256','32',
            '--operand-pipeline','--stages','4','--register-stages','4','--capacities-kib','1536']
        with (dest/'run.log').open('w') as log:subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
        summary=json.loads((dest/'summary.json').read_text());r=json.loads((dest/'l2_1536KiB.report.json').read_text())
        assert summary['input_sha256']==baseline['input_sha256']
        assert json.loads((dest/'placement.json').read_text())==json.loads((control/'placement.json').read_text())
        old=json.loads((control/'l2_1536KiB.report.json').read_text())
        assert r['accounting']['work']==old['accounting']['work']
        if rate==2048:
            for k in ('cycles','compute_cycles','drain_cycles','memory_stats','physical_service_cycles','accounting','events'):assert r[k]==old[k],k
        row=dict(rate_bytes_per_cycle=rate,tbps=rate*1.3/1000,**summary['records'][0],directory=str(dest),command=command,
            profile_sha256=summary['base_profile_sha256'],dsl_sha256=summary['input_sha256'],control_exact=(rate==2048))
        (dest/'receipt.json').write_text(json.dumps(row,indent=2));print(json.dumps(row),flush=True);return row
    with ThreadPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(run,[1024,2048,3072,4096,8192,32768]))
    (a.output/'completed.json').write_text(json.dumps(dict(control=str(control),scope='Only shared LLC read/write bandwidth fields change; capacity/latency/CE/HBM/TSM/DSL/placement fixed.',rows=rows),indent=2))

if __name__=='__main__':main()
