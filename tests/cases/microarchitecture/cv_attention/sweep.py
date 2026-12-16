"""Reproducible full-grid single-factor candidates; no hardware edits."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

CASES = [
    ('baseline',64,64,False,512),
    ('head32_serial',64,32,False,512),
    ('head32_overlap',64,32,True,512),
    ('head16_serial',64,16,False,512),
    ('head16_overlap',64,16,True,512),
    ('cta32',32,32,False,512),
    ('cta16',16,16,False,512),
    ('cta32_head16',32,16,True,512),
    ('pv256',64,64,False,256),
    ('pv128',64,64,False,128),
    ('head32_pv256',64,32,True,256),
]

def main():
    p=argparse.ArgumentParser(); p.add_argument('output',type=Path); a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    rows=[]
    for name,heads,chunk,overlap,col in CASES:
        out=a.output/name
        if not (out/'result.json').exists():
            cmd=[sys.executable,str(Path(__file__).with_name('run.py')),'--output',str(out),
                 '--heads',str(heads),'--chunk',str(chunk),'--columns',str(col)]
            if overlap: cmd.append('--overlap')
            with (a.output/(name+'.log')).open('w') as log:
                subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
        r=json.loads((out/'result.json').read_text()); r['case']=name
        rows.append(r)
        (a.output/'comparison.json').write_text(json.dumps(rows,indent=2))
        print(name,r['microseconds'],r['cube_busy'],flush=True)

if __name__=='__main__': main()
