"""Fixed-profile, complete-grid candidates; resumable completed receipts."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

# name, M tile, QK K tile, Q slots, PV N tile, output slots, early V, ordered PV
CASES=[
 ('baseline',64,512,1,512,1,False,False),
 ('m64_k64',64,64,4,128,2,False,False),
 ('m64_early',64,64,4,128,2,True,False),
 ('m128_late',128,64,2,128,2,False,False),
 ('m128_early',128,64,2,128,2,True,False),
 ('m128_ordered',128,64,2,128,2,True,True),
 ('m256_late',256,64,2,128,2,False,False),
 ('m256_early',256,64,2,128,2,True,False),
 ('m256_ordered',256,64,2,128,2,True,True),
 ('m256_k32',256,32,4,128,2,True,True),
 ('m512_early',512,64,2,64,1,True,False),
 ('m512_ordered',512,64,2,64,1,True,True),
]

def main():
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    rows=[]
    for name,bm,bk,qs,bv,os,early,ordered in CASES:
        dest=a.output/name
        if not (dest/'result.json').exists():
            cmd=[sys.executable,str(Path(__file__).with_name('run.py')),'--output',str(dest),
                 '--bm',str(bm),'--bk',str(bk),'--q-slots',str(qs),'--bv',str(bv),'--out-slots',str(os)]
            if early:cmd.append('--early-v')
            if ordered:cmd.append('--ordered-pv')
            with (a.output/(name+'.log')).open('w') as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,check=True)
        r=json.loads((dest/'result.json').read_text());r['case']=name;rows.append(r)
        (a.output/'summary.json').write_text(json.dumps(rows,indent=2))
        print(name,r['microseconds'],r['cube_busy'],flush=True)

if __name__=='__main__':main()
