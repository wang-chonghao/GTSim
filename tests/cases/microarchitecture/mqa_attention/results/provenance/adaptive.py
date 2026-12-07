"""Run one explicitly selected single-factor round, preserving every receipt."""
import argparse,json,subprocess,sys
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('parent',type=Path);p.add_argument('output',type=Path)
p.add_argument('factor');p.add_argument('values',nargs='+',type=int)
p.add_argument('--hypothesis',default='');a=p.parse_args()
parent=json.loads((a.parent/'result.json').read_text());a.output.mkdir(parents=True,exist_ok=False)
record=dict(parent=str(a.parent),factor=a.factor,hypothesis=a.hypothesis,control_us=parent['microseconds'],candidates=[])
for value in a.values:
    params=dict(parent['parameters'])
    params[a.factor]=bool(value) if isinstance(params.get(a.factor),bool) else value
    dest=a.output/(a.factor+'_'+str(value));cmd=[sys.executable,str(Path(__file__).with_name('run.py')),'--output',str(dest)]
    for key,v in params.items():
        if isinstance(v,bool):
            if v:cmd.append('--'+key.replace('_','-'))
        else:cmd += ['--'+key.replace('_','-'),str(v)]
    with (a.output/(dest.name+'.log')).open('w') as log:
        rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT).returncode
    row=dict(case=dest.name,returncode=rc,command=cmd)
    if rc==0:
        r=json.loads((dest/'result.json').read_text());assert r['profile_sha256']==parent['profile_sha256']
        row.update(us=r['microseconds'],residency=r['residency'],cube_busy=r['cube_busy'])
    record['candidates'].append(row);(a.output/'round.json').write_text(json.dumps(record,indent=2));print(json.dumps(row),flush=True)
