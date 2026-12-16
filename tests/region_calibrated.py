"""Analytic calibrated-mode regressions, independent of measured kernel times."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from region_basic import compute, run
from region_memory import memory_program
from gtsim_region_model import Profile, default_profile, Program
from gtsim_region_calibration import Calibration
from gtsim_region_runtime import Simulator
from gtsim_sdk_refine import check_coverage, indexed_operations, verify_indexed, verify_supplements
from gtsim_copy_waits import parse_schedule


def hw(**kwargs):
    return Profile(default_profile(), 'calibrated', Calibration(**kwargs))


def loads(groups, serial=False, path='kvd'):
    d = memory_program(512, repeat=1)
    d['templates'][0]['operations'] = [
        dict(id=str(i), kind='memory', access='read', allocation='data', path=path,
             ranges=group, depends=[str(i-1)] if i and serial else [])
        for i,group in enumerate(groups)]
    return d


def chain(n, count, scope='elementwise'):
    d = compute([dict(id=str(i),kind='vector',op='fma',dtype='float32',elements=n,
                      depends=[str(i-1)] if i else []) for i in range(count)])
    d['templates'][0]['dependency_scope'] = scope
    return d


class CalibrationTests(unittest.TestCase):
    def test_dram_accounting_and_rounding(self):
        # One interval crosses 16 B. Another shares its last sector.
        d = loads([[[15,17],[22,25]]])
        policy = dict(kvd_fill_bytes=1,l2_fill_bytes=1,llc_fill_bytes=1)
        for charge,expected in [(False,5),(True,32)]:
            r = run(d,hw(**policy,round_dram_reads=charge))['memory_stats']
            self.assertEqual(r['HBM:estimated_sectors'],2)
            self.assertEqual(r['HBM:requested_bytes'],5)
            self.assertEqual(r['bytes:HBM:read'],expected)
            self.assertEqual(r['LLC:fill_bytes'],5)

    def test_read_tail_is_incremental_and_local(self):
        def check(d,count):
            base = run(d,hw())
            zero = run(d,hw(kvd_read_tail_cycles=0))
            tuned = run(d,hw(kvd_read_tail_cycles=90))
            self.assertAlmostEqual(tuned['cycles']-zero['cycles'],count*90)
            self.assertAlmostEqual(base['cycles']-zero['cycles'],count*8)
            for key,counted in base['memory_stats'].items():
                if 'bytes' in key:
                    self.assertEqual(counted,tuned['memory_stats'][key])
            self.assertEqual(base['physical_service_cycles'],tuned['physical_service_cycles'])
        check(loads([[[0,1]]]*3,True),3)
        check(loads([[[0,1]]]*3,True,'l2'),0)
        check(memory_program(128,'write',1),0)
        for bad in (-1, True, float('nan')):
            with self.assertRaises(ValueError):
                Calibration(kvd_read_tail_cycles=bad)

    def test_read_injection_budget(self):
        d = loads([[[0,64]],[[64,128]]])
        p = hw(dram_read_gbps_per_cta=0.13,dram_read_saturation_gbps=1.3)
        a = run(d,p)
        self.assertAlmostEqual(a['physical_service_cycles']['cta0:READ_INJECTION'],1280)
        self.assertAlmostEqual(a['physical_service_cycles']['device:READ_SATURATION'],128)
        self.assertGreaterEqual(a['cycles'],1280)
        self.assertGreater(a['cycles'],run(d,hw())['cycles'])
        self.assertNotEqual(list(p.calibration.read_limits(0,64,1300))[0][0],
                            list(p.calibration.read_limits(1,64,1300))[0][0])
        two = memory_program(128,'read',1,ctas=2)
        b = run(two,hw(merge_misses=False,dram_read_gbps_per_cta=0.13))
        for i in range(2):
            self.assertAlmostEqual(b['physical_service_cycles'][f'cta{i}:READ_INJECTION'],1280)
        self.assertLess(b['cycles'],2560)
        w = memory_program(128,'write',1)
        self.assertEqual(run(w,p)['cycles'],run(w,hw())['cycles'])

    def test_event_window(self):
        from gtsim_calibration_evidence import timing
        r = dict(case='gemm',timing='graph',clock_note='1300',target='ppu',device='x',
                 pass_configs={},seed=7,warmup=20,static_bindings={},source={},torch='t',tilelang='v',
                 binary=dict(sha256='a'*64),status='passed',validation=dict(status='passed'))
        rows = [dict(r,hot_launches_per_sample=n,hot_us=[4+2/n]*3) for n in (1,4,16)]
        self.assertIsNone(timing(rows)['candidate'])
        self.assertIsNone(timing(rows,5)['candidate'])
        policy = Calibration(event_launches=4,**timing(rows,3)['candidate'])
        x = policy.comparison(dict(microseconds=3,compute_cycles=2600,drain_cycles=1300),1300)
        self.assertEqual(x['event_us_per_launch_if_serial'],4.5)
        self.assertEqual(x['kernel_with_drain_us'],3)
        rows[0]['timing']='event'
        with self.assertRaises(ValueError):
            timing(rows)
        with self.assertRaises(ValueError):
            Calibration(event_launches=0)

    def test_conversion_issue(self):
        from gtsim_sdk_refine import conversion_window, add_conversion_work
        seq = ['tsm.ld.b32','v.cnvt.f32.f16','v.shll.b32','v.or.b32','tsm.st.b64']
        spec = dict(path='reviewed_issue_proxy',dtypes=['float16','float32'],elements_per_lane=2,
                    histogram={op:1 for op in seq[1:4]})
        reviewed = conversion_window(seq,spec)
        for wrong in ['s.cbr.az','v.exp2.f32','v.mov.b32']:
            with self.assertRaises(ValueError):
                conversion_window(seq[:2]+[wrong]+seq[2:],spec)
        t = dict(operations=[
            dict(id='rd',kind='port',port='TSM',bytes=128),
            dict(id='cv',kind='vector',op='cast',dtype='float16',output_dtype='float32',
                 elements=64,depends=['rd']),
            dict(id='st',kind='port',port='TSM',bytes=256,depends=['cv'])])
        self.assertEqual(add_conversion_work(t,reviewed),32)
        r = run(compute(t['operations']),hw())
        self.assertEqual(r['accounting']['work']['pasm_extra_lane_ops'],32)
        self.assertEqual(r['accounting']['work']['useful_elements'],64)
        self.assertEqual(r['physical_service_cycles']['cu0:SIMD'],96/128)
        with self.assertRaises(ValueError):
            add_conversion_work(t,reviewed)

    def test_mask_path_overlaps_existing_service(self):
        ops=[dict(kind='mask_chain',id='ctrl',compare_steps=2,mask_steps=8,source='reviewed'),
             dict(kind='vector_issue',id='simd',lane_ops=512),
             dict(kind='delay',id='join',cycles=0,source='join',depends=['ctrl','simd'])]
        d=compute(ops)
        result=run(d,hw())
        self.assertEqual(result['cycles'],16)
        self.assertEqual(result['physical_service_cycles']['cu0:SIMD'],4)
        self.assertEqual(run(d,hw(dependency_latency=False))['cycles'],4)
        self.assertEqual(run(d,hw(mask_issue_cycles=0))['cycles'],8)
        with self.assertRaises(ValueError):
            run(d,Profile(default_profile(),'basic'))
        for x in [dict(compare_steps=0),dict(mask_steps=-1),dict(mask_steps=True)]:
            with self.assertRaises(ValueError):
                run(compute([dict(ops[0],**x)]),hw())

    def test_vector_chain(self):
        for n,expected in [(32,40),(128,40),(256,41),(512,43),(1024,83),(4096,323)]:
            d = chain(n,10)
            self.assertEqual(run(d,hw())['cycles'],expected)
            self.assertEqual(run(d,hw(dependency_latency=False))['cycles'],10*n/128)
            self.assertEqual(run(d)['cycles'],10*n/128)
        self.assertEqual(run(chain(1024,2,'complete'),hw())['cycles'],22)

    def test_dependency_timer_releases_fu(self):
        p = hw()
        p.values['cu_count']='1'
        d = chain(128,2)
        d['grid'][0] = 2
        r = run(d,p)
        self.assertEqual(r['cycles'],9)
        self.assertEqual(r['physical_service_cycles']['cu0:SIMD'],4)

    def test_shuffle_and_bf16_recurrence(self):
        d = compute([dict(id='shuffle',kind='vector',op='shuffle_xor',dtype='float32',elements=32)])
        self.assertEqual(run(d,hw())['cycles'],6)
        m = compute([dict(id='mma',kind='cube',dtype='bfloat16',mnk=[16,16,64])])
        self.assertEqual(run(m,hw())['cycles'],40)
        self.assertEqual(run(m,hw())['physical_service_cycles']['cu0:CUBE'],4)

    def test_aligned_read_and_warp_union(self):
        d = loads([[[i,i+16]] for i in range(0,64,16)],True)
        r = run(d, hw())['memory_stats']
        self.assertEqual(r['bytes:HBM:read'],64)
        self.assertEqual(r['KVD:hit_bytes'],48)
        self.assertEqual(r['KVD:miss_bytes'],16)
        self.assertEqual(run(d)['memory_stats']['KVD:hit_bytes'],0)
        d = loads([[[0,8],[16,24],[60,68]]])
        stats = run(d,hw())['memory_stats']
        self.assertEqual(stats['bytes:HBM:read'],128)
        self.assertEqual(stats['logical_submitted_bytes'],24)
        self.assertEqual(stats['bytes:KVD:read'],24)

    def test_merge_partial_and_disabled(self):
        d = loads([[[0,16]],[[48,68]],[[64,68]]])
        r = run(d,hw())['memory_stats']
        self.assertEqual(r['KVD:merged_fill_bytes'],128)
        self.assertEqual(r['bytes:HBM:read'],128)
        self.assertEqual(run(d,hw(merge_misses=False))['memory_stats']['bytes:HBM:read'],256)
        self.assertEqual(run(d,hw(),strategy='scan')['cycles'],run(d,hw())['cycles'])

    def test_l2_bypass_and_per_level_grains(self):
        d = loads([[[0,8]], [[16,24]], [[48,56]]],True)
        p = hw(kvd_fill_bytes=16,l2_fill_bytes=32,llc_fill_bytes=64)
        st = run(d,p)['memory_stats']
        self.assertEqual([st[x+':fill_bytes'] for x in ('KVD','L2','LLC')],[48,64,64])
        p.values['local_cache_bytes']='0'
        st = run(d,p)['memory_stats']
        self.assertNotIn('L2:fill_bytes',st)
        self.assertEqual(st['bytes:HBM:read'],64)

    def test_dirty_subline(self):
        sim = Simulator(Program(loads([[[16,32]]]),hw()))
        sim.memory.cache('LLC',0).fill('data',[(0,16)],True)
        st = sim.run()['memory_stats']
        self.assertEqual(st['bytes:HBM:read'],48)
        self.assertEqual(st['final_writeback_bytes'],16)

    def test_tsm_balanced(self):
        read = dict(id='m',kind='port',port='MATRIX_TSM_READ',bytes=51200)
        write = dict(id='s',kind='port',port='TSM',bytes=25600)
        for f,cycles in [(0,100),(.775,155),(1,200)]:
            p = hw(tsm_shared_fraction=f)
            p.values['shared_latency_cycles']='0'
            for ops in ([read],[write],[read,write],[read,dict(read,id='n')]):
                expected = 100 if len(ops)==1 else cycles if ops[1]==write else 200
                self.assertAlmostEqual(run(compute(ops),p)['cycles'],expected)

    def test_invalid_policy(self):
        for opts in [dict(kvd_fill_bytes=3),dict(tsm_shared_fraction=1.1),dict(sfu_cycles=-1)]:
            with self.assertRaises(ValueError):
                hw(**opts)

    def test_signed_scalar_address(self):
        spec = dict(kind='sync',lines=[1,3],rounds=1,warps=1,lane_bytes=16)
        code = ['vmem.ld.b32x4.sign vreg[0:3], [0] @sreg[6:7]',
                's.wait vldcnt(0)','tsm.st.b32x4 vreg[0:3], [0]']
        self.assertTrue(parse_schedule(code,spec)['path_verified'])
        with self.assertRaises(ValueError):
            parse_schedule([code[0],code[2]],spec)

    def test_indexed(self):
        spec = dict(warp_slots=[[[0,1]]],lane_bytes=16,row_bytes=32,row_count=3,
                    loop_repeats=1,allocation='x')
        asm = ['vmem.ld.b32.ga.p vreg9, [0] @sreg[2:3]', 's.wait vldcnt(0)',
               'vmem.ld.b32x4 vreg[0:3], [0] @vreg[2:3]', 's.wait vldcnt(0)',
               'tsm.st.b32x4 vreg[0:3], [0]']
        self.assertEqual(verify_indexed(asm*2,spec),2)
        with self.assertRaises(ValueError):
            verify_indexed((asm[:3]+asm[4:])*2,spec)
        def template():
            return dict(operations=[dict(kind='memory',id='l',access='read',allocation='x',
                        path='kvd',ranges=[[32,64]],logical_bytes=32),
                        dict(kind='port',id='s',port='TSM',bytes=64,depends=['l'])])
        t = template()
        self.assertEqual(indexed_operations(t,spec,[-1,1],0),32)
        self.assertEqual(t['operations'][1]['depends'],['indexed_0'])
        with self.assertRaisesRegex(ValueError,'multiset'):
            indexed_operations(template(),spec,[0,-1],0)

    def test_duplicate_addresses_keep_all_possible_producers(self):
        spec = dict(warp_slots=[[[0],[1]]], lane_bytes=16, row_bytes=16, row_count=2, allocation='x')
        ops = [dict(kind='memory',id=i,access='read',allocation='x',path='kvd',
                    ranges=[[0,16]],logical_bytes=16) for i in ['a','b']]
        ops += [dict(kind='port',id='s'+i,port='TSM',bytes=16,depends=[i]) for i in ['a','b']]
        t = dict(operations=ops)
        self.assertEqual(indexed_operations(t,spec,[0,0],0),32)
        for store in t['operations'][2:]:
            self.assertEqual(store['depends'],['indexed_0','indexed_1'])

    def test_gate_and_lowering(self):
        a = dict(copy_calibration=dict(mode='pasm',origins={}),sdk_uncovered_transfers=['indirect'])
        with self.assertRaises(ValueError):
            check_coverage(a)
        spec = dict(lines=[2,2],kind='vector',device_nodes=[3],dtype='float32',
                    op='div',path='normal_serial',opcodes=['v.rcp.f32'])
        def bind(text):
            return verify_supplements(dict(refinements={'op1':spec}),['kernel:',text],
                                      1,3,dict(operations={'op1':dict(device_nodes=[3])}),[])
        self.assertEqual(bind('v.rcp.f32 vreg0, vreg2')['op1']['expansion'],['rcp'])
        with self.assertRaises(ValueError):
            bind('v.mul.f32 vreg0, vreg2, vreg3')


if __name__ == '__main__':
    unittest.main()
