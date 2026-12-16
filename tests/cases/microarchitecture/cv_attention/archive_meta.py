"""Save generator snapshots and the tracked dirty-tree provenance without changing git."""
import hashlib
import argparse
import json
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
parser=argparse.ArgumentParser();parser.add_argument('--label');args=parser.parse_args()
out=HERE/'results/provenance'
if args.label:out=out/args.label
out.mkdir(parents=True,exist_ok=True)
files=list(HERE.glob('*.py'))+[ROOT/'configs/ppu15/device.cfg',
    ROOT/'tests/cases/deepseek_v41/batch_20261202/source/config.json']
hashes={}
for f in files:
    dest=out/f.name
    shutil.copy2(f,dest)
    hashes[str(f.relative_to(ROOT))]=hashlib.sha256(f.read_bytes()).hexdigest()
(out/'tracked-worktree.patch').write_bytes(subprocess.check_output(['git','diff','--binary','HEAD'],cwd=ROOT))
(out/'metadata.json').write_text(json.dumps(dict(hashes=hashes,
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
    note='Patch includes pre-existing tracked changes; this experiment does not modify simulator/profile. Untracked experiment sources are snapshotted separately. DSL hashes normalize CRLF to LF; audit also records raw file hashes.'),indent=2))
note='''

## 2026-12-04: PPU15 CV attention DSL (256 tokens, H64 D512 W128)

Entry: tests/cases/microarchitecture/cv_attention/README.md; frozen receipts in its results/.
17 full-grid candidates, unchanged basic PPU15 profile, full-window FP32 softmax and FP16 probability.
Best PV-column128: 65.829283 us vs 70.486446 us (6.61% shorter); exact full-grid replay.
Small head groups repeat KV TSM reads and lose. PV64/32 also lose to PV128.
Explicit next-query Q/KV prefetch: q2h32 80.621097 ->72.139982 us; q4h16 110.726345 ->81.757053 us.
Both remain slower than the one-query64-head winner. No free slots or hardware-rate edits.
Full address/output/Cube-work proof, first/middle/last token numerical reconstruction (all heads), max abs 5.22e-6.
No compiler/ISA or hardware execution proof; physical operand layouts remain unverified.
DSL/profile/engine hashes, numerical evidence, sampled traces, dirty patch and generator snapshots archived.
Repro commands and buffering contract are in README; offline report result/PPU15-CV-attention-optimization.html.
'''
for skill in ('gtsim-ppu15-tune','gtsim-tile-audit'):
    f=ROOT/'skills'/skill/'references/batch-20261203.md'
    content=f.read_text(encoding='utf-8') if f.exists() else ''
    if '2026-12-04: PPU15 CV attention DSL' not in content:
        f.write_text(content+note,encoding='utf-8')
print('Archived source provenance and skill receipts.')
