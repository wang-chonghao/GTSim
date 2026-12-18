"""Offline PASM reverse-coverage regressions. No SDK, hardware, or timings."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from gtsim_sdk_review import inventory, sha
from gtsim_sdk_reverse import audit


def memory(name, length, path='kvd', depends=()):
    return dict(id=name, kind='memory', allocation=name, access='read', path=path,
                depends=list(depends), ranges=[[0, length]])


def group(name, opcode, site, key, **kw):
    return dict(id=name, opcode=opcode, sites=[site], target=dict(key=key),
                reason='Reviewed opcode, operand range and lane predicate', **kw)


def edge(src, dst):
    return {'id': 'ready', 'from': src, 'to': dst, 'reason': 'Address uses reload result'}


class Reverse(unittest.TestCase):
    def setUp(self):
        self.doc = dict(analysis=dict(copy_calibration=dict(kernel='foo', bundle_sha256='a'*64, origins={}),
                                      region_origins={}, implementation=dict(operations=[])),
                        cta=dict(warps=2), lanes=1,
                        phases=[dict(iterations=1, regions=[dict(id='r', template='t')])],
                        templates=[dict(id='t', chunks=1, operations=[])])
        self.ops = self.doc['templates'][0]['operations']
        self.ops.extend([memory('scratch', 64), memory('payload', 128, depends=['scratch'])])
        self.start(['vmem.ld.b32.ga.p vreg1, [sreg3]', 's.wait vldcnt(0)',
                    'vmem.ld.b32x4 vreg[2:5], [vreg1]', 'simt.exit'])
        self.plan.update(loops=[[2, 4, 2]], edges=[edge('index', 'kv')], groups=[
            group('index', 'vmem.ld.b32.ga.p', 2, 'memory:scratch:read:kvd', lanes=[4, 4]),
            dict(id='wait', opcode='s.wait', sites=[3], edges=['ready'], reason='vldcnt(0)'),
            group('kv', 'vmem.ld.b32x4', 4, 'memory:payload:read:kvd', mask_histogram=[[0, 2], [4, 2]]),
            dict(id='exit', opcode='simt.exit', sites=[5], ignore=True, reason='kernel exit')])
        self.groups = self.plan['groups']

    def start(self, lines):
        self.asm = '\n'.join(['foo:', *lines, '.size foo, .-foo', 'other:', 'unknown.x r']).encode()
        self.inv = inventory(self.doc, self.asm)
        self.plan = audit(self.doc, self.asm, self.inv, self.digest())['plan_draft']
        self.plan['control_review'] = 'Two warps, fixed paths. Predicate read precedes masked payload.'

    def digest(self):
        return sha(json.dumps(self.doc).encode())

    def run_audit(self):
        self.plan['identity']['dsl_sha256'] = self.digest()
        return audit(self.doc, self.asm, self.inv, self.digest(), self.plan)

    def test_masked_lanes_and_function_scope(self):
        result = self.run_audit()
        self.assertEqual(result['status'], 'coverage_passed')
        self.assertEqual(result['static_by_status'], {'Mapped': 3, 'Ignored': 1})
        self.assertEqual([result['groups'][i]['pasm_work'] for i in (0, 2)], [64, 128])
        self.groups[2]['mask_histogram'] = [[4, 2]]
        with self.assertRaisesRegex(ValueError, 'warp visits'):
            self.run_audit()

    def test_masked_out_payload_still_needs_predicate(self):
        self.ops.pop()
        self.groups[2].pop('target')
        self.groups[2]['mask_histogram'] = [[0, 4]]
        result = self.run_audit()
        self.assertEqual(result['groups'][0]['pasm_work'], 64)
        self.assertEqual(result['groups'][2]['pasm_work'], 0)
        self.assertIn('dependency_mismatch', result['blockers'])

    def test_missing_load_and_missing_dependency_are_separate(self):
        self.ops[1]['depends'] = []
        result = self.run_audit()
        self.assertEqual(result['edges'][0]['missing'], 1)
        self.assertEqual(result['groups'][1]['status'], 'Mismatch')
        self.assertFalse(result['unclaimed_dsl_work'])
        self.ops.pop(0)
        result = self.run_audit()
        self.assertEqual(result['groups'][0]['target']['delta'], -64)
        self.assertEqual(result['groups'][2]['target']['delta'], 0)

    def test_aggregate_byte_match_cannot_cover_wrong_pair(self):
        self.ops[:] = [dict(self.ops[0], id='a', ranges=[[0, 32]]),
                       dict(self.ops[0], id='b', ranges=[[32, 64]]),
                       dict(self.ops[1], id='c', depends=['b'], ranges=[[0, 64]]),
                       dict(self.ops[1], id='d', depends=['a'], ranges=[[64, 128]])]
        result = self.run_audit()
        self.assertEqual(result['edges'][0]['missing'], 2)
        self.assertEqual(result['groups'][0]['status'], 'Aggregated')
        self.assertIn('dependency_mismatch', result['blockers'])

    def test_cannot_silently_drop_private_consumer(self):
        self.plan['edges'].clear()
        self.groups[1]['edges'].clear()
        result = self.run_audit()
        self.assertEqual(result['unlinked_private_reads'], ['index'])
        self.assertIn('Uncertain', result['blockers'])

    def test_duplicate_site_or_operation(self):
        self.groups.append(dict(self.groups[0], id='another'))
        with self.assertRaisesRegex(ValueError, 'claimed twice'):
            self.run_audit()
        self.groups.pop()
        self.groups[2]['target'] = self.groups[0]['target']
        with self.assertRaisesRegex(ValueError, 'claimed twice'):
            self.run_audit()

    def test_missing_activity_and_extra_work(self):
        self.groups[0].pop('lanes')
        self.ops.append(memory('extra', 32))
        result = self.run_audit()
        self.assertEqual(result['groups'][0]['status'], 'Uncertain')
        self.assertEqual(result['unclaimed_dsl_work']['memory:extra:read:kvd'], 32)

    def test_cross_region_requires_completion(self):
        other = dict(id='c', template='consumer', depends=[
            dict(region='r', distance=0, lanes='same', event='complete')])
        payload = self.ops.pop()
        payload['depends'] = []
        self.doc['templates'].append(dict(id='consumer', chunks=1, operations=[payload]))
        self.doc['phases'][0]['regions'].append(other)
        self.plan['edges'][0]['scope'] = 'region'
        self.assertEqual(self.run_audit()['status'], 'coverage_passed')
        for change in [dict(event='issue'), dict(distance=1), dict(region='unrelated')]:
            other['depends'][0] = dict(dict(region='r', distance=0, lanes='same', event='complete'), **change)
            self.assertEqual(self.run_audit()['edges'][0]['missing'], 1)

    def test_nested_machine_loops_and_repeated_requests(self):
        self.plan['loops'] = [[2, 5, 3], [2, 4, 2]]
        self.groups[2]['mask_histogram'] = [[0, 6], [4, 6]]
        for op in self.ops:
            op['repeat'] = 3
        result = self.run_audit()
        self.assertEqual(result['status'], 'coverage_passed')
        self.assertEqual(result['groups'][2]['pasm_work'], 384)
        self.assertEqual(result['groups'][2]['machine_visits'], 6)

    def test_missing_backedge_cannot_pass(self):
        self.ops.clear()
        self.start(['BB1_1:', 's.cbr.az emsk, BB1_1', 'simt.exit'])
        self.plan['groups'] = [
            dict(id='br', opcode='s.cbr.az', sites=[3], ignore=True, reason='Branch control'),
            dict(id='end', opcode='simt.exit', sites=[4], ignore=True, reason='Kernel exit')]
        self.assertEqual(self.run_audit()['undeclared_backedges'], [[2, 3]])
        self.plan['loops'] = [[2, 3, 10]]
        self.assertEqual(self.run_audit()['undeclared_backedges'], [])

    def test_family_has_inventory_but_never_passes(self):
        self.doc['schema'] = 'gtsim.region.family.v1'
        for key in ('templates', 'phases', 'cta'):
            del self.doc[key]
        del self.doc['analysis']['implementation']
        self.start(['v.mm.f32.f8.e4m3.e4m3.m16n16k32', 'vmem.acp.commit.grp'])
        result = self.run_audit()
        self.assertIn('needs_concrete_cta_variants', result['blockers'])
        self.assertEqual([g['family'] for g in result['groups']], ['MMA', 'Barrier'])

    def test_fp8_matrix_uses_warp_shape(self):
        op = 'v.mm.f32.f8.e4m3.e4m3.m16n16k32'
        self.ops[:] = [dict(id='c', kind='cube', dtype='float8_e4m3', mnk=[32, 16, 32])]
        self.start([op])
        self.plan['groups'] = [group('mma', op, 2, 'cube:float8_e4m3', lanes=[32, 32])]
        self.assertEqual(self.run_audit()['status'], 'coverage_passed')
        self.plan['groups'][0]['lanes'] = [16, 32]
        self.assertIn('Uncertain', self.run_audit()['blockers'])

    def test_binding(self):
        for key in self.plan['identity']:
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'artifact identity'):
                audit(self.doc, self.asm, self.inv, self.digest(),
                      dict(self.plan, identity={**self.plan['identity'], key: 'stale'}))

    def test_unknown_never_ignored(self):
        self.ops.clear()
        self.start(['mystery.ld.b32 x', 's.new_opcode x'])
        self.assertEqual(self.run_audit()['static_by_status'], {'Uncertain': 2})
        self.plan['groups'] = [dict(id='x', opcode='mystery.ld.b32', sites=[2],
                                    ignore=True, reason='unknown')]
        with self.assertRaisesRegex(ValueError, 'cannot ignore'):
            self.run_audit()

    def test_copy_command_route_and_destination(self):
        self.ops[:] = [dict(kind='copy_command', commands=2, id='cmd'), memory('src', 512, 'l2', ['cmd']),
                       dict(kind='port', port='TSM', bytes=512, id='dst', depends=['src'])]
        for op in ('vmem.aiu.ld.tsm.l1.p1.2d.b32.kp0', 'vmem.ld.tsm.b32x4'):
            self.start([op + ' [sreg1], vreg2'])
            self.plan['groups'] = [group('copy', op, 2, 'memory:src:read:l2', lanes=[16, 16],
                                         command=dict(key='copy_command'), destination=dict(key='port:TSM'))]
            if 'aiu' in op:
                self.plan['groups'][0]['bytes_per_issue'] = 256
            self.assertEqual(self.run_audit()['status'], 'coverage_passed')
            self.ops[-1]['depends'] = []
            self.assertIn('Mismatch', self.run_audit()['blockers'])
            self.ops[-1]['depends'] = ['src']

    def test_compute_work_and_wrong_fu(self):
        self.ops[:] = [dict(id='c', kind='cube', dtype='bfloat16', mnk=[32, 16, 16]),
                       dict(id='v', kind='vector', op='add', dtype='float32', elements=64),
                       dict(id='s', kind='vector', op='exp2', dtype='float32', elements=64),
                       dict(id='h', kind='vector', op='shuffle', dtype='float32', elements=64)]
        ops = ['v.mma.f32.bf16.m16n16k16', 'v.add.f32', 'v.exp2.f32', 'v.shuffle.bfly.b32']
        self.start(ops)
        keys = ['cube:bfloat16', 'vector:add:float32', 'vector:exp2:float32', 'vector:shuffle:float32']
        gs = [group(op, op, i, key, lanes=[32, 32]) for i, (op, key) in enumerate(zip(ops, keys), 2)]
        self.plan['groups'] = gs
        self.assertEqual(self.run_audit()['status'], 'coverage_passed')
        gs[1]['target'], gs[2]['target'] = gs[2]['target'], gs[1]['target']
        self.assertEqual(self.run_audit()['static_by_status']['Mismatch'], 2)

    def test_cli_gate_saves_report_and_preserves_legacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'d.json').write_bytes(json.dumps(self.doc).encode())
            (root/'a.s').write_bytes(self.asm)
            (root/'p.json').write_bytes(json.dumps(self.plan).encode())
            def run(out, *args):
                proc = subprocess.run([sys.executable, '-B', str(SCRIPTS/'gtsim_sdk_review.py'),
                                       'd.json', 'a.s', '--out', out, *args], cwd=root, capture_output=True)
                self.assertTrue((root/out).exists(), proc.stderr)
                return proc.returncode, json.loads((root/out).read_bytes())
            self.assertNotIn('reverse', run('legacy.json')[1])
            code, partial = run('partial.json', '--require-reverse-coverage')
            self.assertEqual(code, 2)
            self.assertEqual(partial['reverse']['status'], 'blocked')
            code, checked = run('pass.json', '--require-reverse-coverage', '--reverse-plan', 'p.json')
            self.assertEqual(code, 0)
            self.assertEqual(checked['reverse']['status'], 'coverage_passed')


if __name__ == '__main__':
    unittest.main()
