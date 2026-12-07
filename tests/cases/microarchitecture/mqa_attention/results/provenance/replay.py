"""Replay archived parameters through the current builder into a fresh directory."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--case');a=p.parse_args()
here=Path(__file__).resolve().parent
rows=json.loads((here/'results/summary.json').read_text())['candidates']
if a.case:rows=[r for r in rows if r['case']==a.case]
if not rows:raise ValueError('Unknown archived case')
for r in rows:
    cmd=[sys.executable,str(here/'run.py'),'--output',str(a.output/r['case'])]
    for k,v in r['parameters'].items():
        if isinstance(v,bool):
            if v:cmd.append('--'+k.replace('_','-'))
        else:cmd.extend(['--'+k.replace('_','-'),str(v)])
    subprocess.run(cmd,check=True)
