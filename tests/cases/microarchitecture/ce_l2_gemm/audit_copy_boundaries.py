"""Case-specific compiler/DSL boundary audit; no timing or hardware fitting.

Reads frozen GEMM compiler evidence, recompiles its bundle with the current
adaptor and checks completion ancestry. Does not interpret arbitrary PASM.
"""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
from gtsim_region_model import Profile, default_profile
from gtsim_region_tile import compile_bundle

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'results/benchmark-matrix-20261207/source'


def inspect(case):
    folder = SOURCE / case
    compiler = next(x for x in json.loads((SOURCE / 'comparison.json').read_text()) if x['case'] == case)
    for name in ('kernel.hg', 'device.tir', 'official.pasm'):
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == compiler['files'][name]
    bundle = folder / 'bundle.json.gz'
    doc = compile_bundle(json.loads(gzip.decompress(bundle.read_bytes())), Profile(default_profile(), model='basic'))
    assert len(doc['phases']) == 1 and doc['phases'][0]['iterations'] == 1
    templates = {t['id']: t for t in doc['templates']}
    ancestors, copies = {}, {'global0': [], 'global1': []}
    for region in doc['phases'][0]['regions']:
        parents = [edge['region'] for edge in region['depends']]
        assert all(edge['distance'] == 0 and edge['event'] == 'complete' for edge in region['depends'])
        assert all(parent in ancestors for parent in parents)
        closure = set(parents)
        for parent in parents:
            closure.update(ancestors[parent])
        ancestors[region['id']] = closure
        for op in templates[region['template']]['operations']:
            if op['kind'] == 'memory' and op.get('access') == 'read' and op.get('allocation') in copies:
                copies[op['allocation']].append(region['id'])
    a, b = copies['global0'], copies['global1']
    assert len(a) == len(b)
    pairs = [dict(a=x, b=y, a_completion_precedes_b=x in ancestors[y]) for x, y in zip(a, b)]
    origins = doc['analysis']['implementation']['operations']
    boundaries = [t for t in doc['templates'] if all(
        op['kind'] == 'delay' and op['cycles'] == 0 for op in t['operations'])]
    result = dict(case=case, tiles_per_operand=len(a),
                  zero_cost_boundaries=len(boundaries),
                  ordered_pairs=sum(p['a_completion_precedes_b'] for p in pairs),
                  copy_origins_with_lower_sync=[k for k,v in origins.items()
                      if not v['matrix_types'] and 'tirx.tvm_storage_sync' in v['calls']],
                  first_pairs=pairs[:4], source_hashes=compiler['files'],
                  bundle_sha256=hashlib.sha256(bundle.read_bytes()).hexdigest())
    if case == 'tl-k16s8':
        source = (folder / 'kernel.hg').read_text()
        first_a = source.index('*(uint4*)(((bfloat16_t*)a)')
        first_b = source.index('tl::aiu_load(')
        assert '__syncthreads();' in source[first_a:first_b]
        pasm = (folder / 'official.pasm').read_text()
        store = pasm.index('tsm.st.b32x4')
        aiu = pasm.index('vmem.aiu.ld.tsm')
        between = pasm[store:aiu]
        assert 'tsmcnt(0)' in between and 's.blksyn.defer' in between
        result.update(status=('completion_boundary_present' if all(p['a_completion_precedes_b'] for p in pairs)
                              else 'confirmed_missing_compiler_completion_boundary'),
                      evidence='A store -> tsmcnt(0) -> CTA sync -> first B AIU; compare DSL ancestry',
                      note='First pair directly proven in PASM; all pairs checked in DSL. Async completion must remain owned by explicit waits.')
    else:
        result.update(status='no_same_A_store_to_B_requirement_established',
                      note='Both operands use AIU. Absence of A-complete -> B is not itself a bug; commit/issue order differs from completion.')
    return result


if __name__ == '__main__':
    results = [inspect(c) for c in ('tl-k64s2', 'tl-k32s4', 'tl-k16s8')]
    if len(sys.argv) > 1:
        output = Path(sys.argv[1])
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(results, indent=2))
