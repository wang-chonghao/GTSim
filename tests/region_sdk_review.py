"""Offline SDK alignment regressions. No card, timing fit or kernel-name rules."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from gtsim_sdk_fragments import serial_loads, lower
from gtsim_sdk_pairs import scan, paired
from gtsim_sdk_refine import butterfly, coverage, lower_butterfly, check_coverage
from gtsim_sdk_review import compare
from gtsim_sdk_ledger import visits, histogram, ledger, check_contract
from gtsim_copy_waits import lower_copy_waits
from gtsim_region_cost import operation
from gtsim_region_model import Profile, default_profile


class Review(unittest.TestCase):
    def test_private_access_inventory_is_scoped_and_static(self):
        from gtsim_sdk_review import private_access_candidates
        lines = ["vmem.st.b32 vreg0, [%tid]", "vmem.ld.b32 vreg0, [vreg1]",
                 "; vmem.ld.b32.ga.p vreg2, [vreg4]", "vmem.st.b32 vreg0, [5 + %tid]",
                 "vmem.ld.b32.ga.p vreg1, [sreg3]", "vmem.ld.b32 vreg0, [vreg1] ; %tid"]
        found = private_access_candidates(lines,2,6)
        self.assertEqual(found['static_read_lines'],[5])
        self.assertEqual(found['static_write_lines'],[4])
        self.assertTrue(found['needs_review'])
        self.assertFalse(private_access_candidates(lines,2,3)['needs_review'])

    def test_machine_visits(self):
        lines = ['kernel:', 'v.mov.b32 a,b', 'loop:', 'v.add.f32 a,b,c',
                 's.wait pipe_flush', 's.cbr.az r,loop', 'simt.exit']
        rows = visits(lines, 1, 7, [(3,6,19),(4,5,2)])
        self.assertEqual(histogram(rows), {'v.mov.b32':1, 'v.add.f32':38,
                                           's.wait':38,'s.cbr.az':19, 'simt.exit':1})
        for loops in ([(2,5,2),(4,6,3)],[(1,8,2)],[(1,3,0)],[(2,5,2),(2,5,3)]):
            with self.assertRaises(ValueError):
                visits(lines, 1, 7, loops)

    def test_physical_ledger(self):
        region = dict(id='r',template='t',reads=[],writes=[],depends=[])
        phase = dict(iterations=2,regions=[region])
        template = dict(id='t',chunks=1,operations=[dict(kind='vector',op='add',elements=16,replicas=4)],
                        steady_operations=[dict(kind='port',port='MATRIX_TSM_READ',bytes=512)],
                        drain_operations=[dict(kind='cube',mnk=[16,16,32])])
        doc = dict(lanes=1,phases=[phase],templates=[template])
        self.assertEqual(ledger(doc)[0],{'lane:add':128,'port:MATRIX_TSM_READ':1024,'cube_flop':32768})
        wrong = copy.deepcopy(doc)
        wrong['templates'][0]['drain_operations'][0]['mnk'][2]=16
        with self.assertRaises(ValueError):
            check_contract(doc,wrong)

    def test_explicit_chunks_are_not_multiplied_twice(self):
        t = dict(id='t',execution='chunk_stream',chunks=2,operations=[
            dict(kind='memory',allocation='x',access='read',path='kvd',ranges=[[i,i+16]])
            for i in (0,16)])
        doc = dict(lanes=1,phases=[dict(iterations=3,regions=[dict(id='r',template='t')])],templates=[t])
        self.assertEqual(ledger(doc)[0]['request:read'],96)
        t.update(execution='stream',operations=[dict(kind='vector',op='add',elements=16)])
        self.assertEqual(ledger(doc)[0]['lane:add'],96)

    def test_immutable_join(self):
        regs=[dict(id=x,template=x,reads=[x],writes=[],depends=[]) for x in ('a','b')]
        def read(x):
            return dict(kind='memory',allocation=x,access='read',ranges=[[0,4]],path='kvd')
        doc=dict(lanes=1,phases=[dict(iterations=1,regions=regs)],
                 templates=[dict(id=x,chunks=1,operations=[read(x)]) for x in ('a','b')])
        alt=copy.deepcopy(doc)
        a,b=alt['templates']
        a['operations'].append(b['operations'].pop())
        alt['phases'][0]['regions'][0]['reads'].append('b')
        join=[('a','b')]
        with self.assertRaises(ValueError):
            check_contract(doc,alt,join)
        alt['phases'][0]['regions'][1]['depends'].append(dict(region='a',distance=0,event='complete'))
        with self.assertRaises(ValueError):
            check_contract(doc,alt)
        self.assertEqual(check_contract(doc,alt,join)['delta'],{})
        a['operations'][1]['shift']=[4,0,0,0,0]
        with self.assertRaises(ValueError):
            check_contract(doc,alt,join)

    def test_interleaved_pairs(self):
        code = ['kernel:', 'vmem.ld.b32 vreg3, [0] @sreg[2:3]',
                'vmem.ld.b32 vreg4, [4] @sreg[2:3]', 's.wait vldcnt(1)',
                'tsm.st.b32 vreg3, [vreg1]', 's.wait vldcnt(0)',
                'tsm.st.b32 vreg4, [4 + vreg1]']
        a,b = scan(code,2,7)['pairs']
        self.assertEqual((a['wait'],b['wait']),(4,6))
        spec = dict(kind='sync',rounds=1,pair=a,lines=[2,5],lane_bytes=4,
                    load_addresses=[a['load_address']])
        with self.assertRaises(ValueError):
            paired(code,spec,1,8)
        spec['counter']='ordered_vector_loads'
        self.assertTrue(paired(code,spec,1,8)['path_verified'])
        for i,other in [(2,'v.mov.b32 vreg3, vreg9'),(3,'s.wait vldcnt(2)'),
                        (4,'tsm.st.b32 vreg3, [vreg9]'),(2,'s.cbr BB0_1'),
                        (2,'vmem.ld.b32 vreg4, [vreg3] @sreg[2:3]')]:
            mutated=code.copy()
            mutated[i]=other
            with self.assertRaises(ValueError):
                paired(mutated,spec,1,8)

    def test_interleaved_scalar_arithmetic(self):
        code=['kernel:', 'vmem.ld.b32 vreg3, [0] @sreg[2:3]',
              's.mulh.u32 sreg5, sreg5, sreg2', 's.csel.b32 sreg2, sreg17, sreg16',
              's.not.b32 sreg2, sreg4', 's.wait vldcnt(0)', 'tsm.st.b32 vreg3, [vreg1]']
        self.assertEqual(len(scan(code,2,7)['pairs']),1)
        code[2]='s.mov.b32 sreg3, vreg3'
        self.assertFalse(scan(code,2,7)['pairs'])

    def test_rounds_in_device_order(self):
        code = ['kernel:', 'vmem.ld.b32 vreg3, [4] @sreg[2:3]',
                'vmem.ld.b32 vreg4, [0] @sreg[2:3]', 's.blksyn.defer 0x0, 0x0',
                's.wait vldcnt(1)', 'tsm.st.b32 vreg3, [4 + vreg1]',
                's.wait vldcnt(0)', 'tsm.st.b32 vreg4, [vreg1]']
        a,b = scan(code,2,8)['pairs']
        spec = dict(kind='sync',rounds=2,pairs=[b,a],lines=[2,8],lane_bytes=4,
                    counter='ordered_vector_loads',load_addresses=[b['load_address'],a['load_address']])
        plan = paired(code,spec,1,9)
        self.assertEqual([g['rounds'] for g in plan['groups']],[[1],[0]])
        self.assertEqual([g['issue_after'] for g in plan['groups']],[[],[]])
        self.assertEqual([g['store_after'] for g in plan['groups']],[[0],[0,1]])
        for change in [dict(pair=a),dict(pairs=[b,b]),dict(rounds=3),dict(active_threads=16),
                       dict(load_addresses=list(reversed(spec['load_addresses']))),
                       dict(pairs=[dict(b,wait=5),a]),dict(lines=[3,8])]:
            with self.assertRaises(ValueError):
                paired(code,dict(spec,**change),1,9)
        for op in ['s.cbr BB0_1','v.mov.b32 vreg4, vreg7','s.wait vldcnt(0)']:
            changed = code.copy()
            changed[3] = op
            with self.assertRaises(ValueError):
                paired(changed,spec,1,9)

    def test_masked_pair(self):
        lines=['kernel:', 'v.cmp.lt.i32 sreg2, vreg17, 0x18','s.lop.emsk sreg3, sreg2 # 0x8',
               's.cbr.az emsk, BB0_2','vmem.ld.b32 vreg1, [0] @sreg[2:3]',
               's.wait vldcnt(0)','tsm.st.b32 vreg1, [0 + vreg17 * 0x4]','BB0_2:']
        pair=scan(lines,2,8)['pairs'][0]
        spec=dict(kind='sync',pair=pair,lines=[5,7],rounds=1,warps=2,active_threads=24,
                  guard_line=2,thread_register='vreg17',allocation='x',lane_bytes=4,
                  load_addresses=[pair['load_address']])
        plan = paired(lines,spec,1,9)
        plan.update(spec=spec,addresses=[[[[0,96]],[]]])
        ops=[dict(id='r',kind='memory',access='read',allocation='x',path='kvd',
                  repeat=1,ranges=[[0,96]],logical_bytes=96,depends=[]),
             dict(id='s',kind='port',port='TSM',bytes=96,depends=['r'])]
        self.assertEqual(len(lower_copy_waits(ops,plan)),2)
        with self.assertRaises(ValueError):
            paired(lines,dict(spec,active_threads=32),1,9)

    def test_read_only_shared_operand(self):
        d=dict(analysis=dict(copy_calibration=dict(mode='pasm',origins={})),
               allocations={'s':dict(storage='tsm'),'r':dict(storage='register')},
               views={'a':dict(allocation='s'),'b':dict(allocation='r')},
               phases=[dict(regions=[dict(template='t',reads=['a'],writes=['b'])])],
               templates=[dict(id='t',operations=[dict(kind='port',port='TSM'),
                         dict(kind='memory',access='read'),dict(kind='vector')])])
        coverage(d)
        check_coverage(d['analysis'])
        d['phases'][0]['regions'][0]['writes']=['a']
        coverage(d)
        with self.assertRaises(ValueError):
            check_coverage(d['analysis'])

    def test_serial_fragments(self):
        lines=['vmem.ld.b8 vreg4, [0] @vreg[2:3]','s.wait vldcnt(0)',
               'v.cnvt.u32.u16 vreg5, vreg4']
        self.assertEqual(serial_loads(lines*2,3)[1]['wait'],7)
        for mid in ('s.wait vldcnt(1)','v.mov.b32 vreg4, vreg5','s.cbr BB1_1'):
            with self.assertRaises(ValueError):
                serial_loads([lines[0],mid,lines[2]],1)
        spec=dict(allocation='x',dtype='float8_e8m0fnu',output_dtype='float32',
                  addresses=[[[[0,1]],[[0,1]]],[[[2,3]],[[2,3]]]])
        t=dict(execution='dag',chunks=1,operations=[
            dict(id='x',kind='memory',access='read',path='kvd',allocation='x',depends=[],
                 ranges=[[10,11],[12,13]],logical_bytes=2,repeat=1),
            dict(id='y',kind='vector',op='cast',dtype=spec['dtype'],output_dtype='float32',
                 elements=2,replicas=64,depends=['x'])])
        with self.assertRaises(ValueError):
            lower(copy.deepcopy(t),dict(spec,addresses=spec['addresses'][:1]*2))
        r=lower(t,spec)
        self.assertEqual((r['lane_bytes'],r['warp_request_bytes'],r['unique_bytes']),(128,4,2))
        self.assertEqual(t['operations'][2]['depends'],['frag0w0'])
        self.assertEqual(t['operations'][3]['depends'],['frag0w1'])
        self.assertEqual(t['operations'][4]['depends'],['frag1w0','frag1w1'])

    def test_butterfly_raw_and_accounting(self):
        code=['v.add.f32 vreg1, vreg0, 0x0',
              'v.shuffle.bfly.b32 vreg2, vreg1.reuse, 0x1, 0x3e0',
              'v.add.f32 vreg3, vreg1, vreg2']
        impl=dict(reduction=dict(op='Sum',stride=1,span=2,offset=0))
        for source in ('vreg7','!vreg1'):
            with self.assertRaises(ValueError):
                butterfly([code[0],code[1].replace('vreg1',source),code[2]],impl)
        t=dict(execution='dag',operations=[
            dict(id='a',kind='vector',op='add',dtype='float32',elements=16,depends=[]),
            dict(id='b',kind='vector',op='shuffle_xor',dtype='float32',elements=32,depends=['a'])])
        lower_butterfly(t,butterfly(code,impl))
        prof=Profile(default_profile(),'calibrated')
        ops=[operation(op,prof) for op in t['operations']]
        self.assertEqual(sum(op.work['useful_flops'] for op in ops),16)
        self.assertEqual(sum(op.work['executed_flops'] for op in ops),64)
        self.assertEqual(ops[-1].depends,('b',))

    def test_indexed_replay_uses_bound_indices(self):
        import json
        import tempfile
        from gtsim_sdk_refine import refine
        from gtsim_sdk_review import sha
        spec = dict(kind='indexed',lines=[12,55],allocation='a',indices='idx',
                    index_strides=[0]*3,source_strides=[0]*3,warp_slots=[[[1],[0]]],
                    lane_bytes=4,row_bytes=4,row_count=2)
        meta = dict(mode='standard',origins={},bundle_sha256='h',kernel='k',target='p',tilelang='t')
        ops = [dict(kind='memory',id='ld',access='read',path='kvd',allocation='a',
                    ranges=[[0,8]],logical_bytes=8,depends=[]),
               dict(kind='port',port='TSM',id='st',bytes=8,depends=['ld'])]
        ref=dict(grid=[1,1,1],analysis=dict(region_origins={'r':'load'},copy_calibration=meta),
                 phases=[dict(iterations=1,regions=[dict(id='r',template='r',depends=[])])],
                 templates=[dict(id='r',execution='chunk_stream',chunks=2,operations=ops)])
        new=copy.deepcopy(ref)
        plans={'load':spec}
        new['analysis']['copy_calibration'].update(mode='pasm',refinements=plans)
        refine(new,plans,dict(idx=[0,1]))
        new=json.loads(json.dumps(new))
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/'idx.json'
            file.write_bytes(b'{"idx":[0,1]}')
            r=dict(input_sha256='b',kernel='k',inputs_sha256=sha(file.read_bytes()),profile_sha256='p',
                   cache_library_sha256='c',effective_parameters={},implementation_sha256={},
                   accounting=dict(work={}))
            delta = compare(ref,new,r,r,file)
            self.assertEqual(len(delta['changes']),1)
            self.assertTrue(any('index scratch' in x for x in delta['review_required']))
            with self.assertRaises(ValueError):
                compare(ref,new,r,r)
            tampered=copy.deepcopy(new)
            tampered['templates'][0]['operations'][1]['depends']=[]
            with self.assertRaises(ValueError):
                compare(ref,tampered,r,r,file)
            file.write_bytes(b'{"idx":[1,0]}')
            with self.assertRaises(ValueError):
                compare(ref,new,r,r,file)

    def test_masked_indexed_stream_preserves_every_zero_store(self):
        from gtsim_sdk_refine import indexed_operations
        spec = dict(lane_bytes=4,row_bytes=4,row_count=2)
        write = dict(kind='port',port='TSM',id='store',bytes=4,depends=[])
        tile = dict(execution='stream',chunks=2,operations=[write])
        before = copy.deepcopy(tile)
        self.assertEqual(indexed_operations(tile,spec,[-1,-1],0),0)
        self.assertEqual(tile,before)
        with self.assertRaisesRegex(ValueError,'missing indexed loads'):
            indexed_operations(tile,spec,[-1,1],0)
        with self.assertRaisesRegex(ValueError,'footprint'):
            indexed_operations(dict(tile,chunks=3),spec,[-1,-1],0)
        with self.assertRaisesRegex(ValueError,'footprint'):
            indexed_operations(dict(tile,execution='chunk_stream'),spec,[-1,-1],0)
        with self.assertRaisesRegex(ValueError,'explicit chunk'):
            indexed_operations(dict(tile,operations=[dict(kind='memory'),write]),spec,[0,1],0)

    def test_contract_delta(self):
        ref=dict(analysis=dict(region_origins={},copy_calibration=dict(
            mode='standard',origins={},bundle_sha256='h',kernel='k',target='p',tilelang='t')),
            phases=[dict(regions=[dict(id='r',depends=[dict(region='prev')])])],templates=[])
        new=copy.deepcopy(ref)
        new['analysis']['copy_calibration']['mode']='pasm'
        report=dict(input_sha256='b',kernel='k',inputs_sha256='i',profile_sha256='p',
                    cache_library_sha256='c',effective_parameters={},implementation_sha256={},
                    accounting=dict(work=dict(useful_flops=4)))
        self.assertEqual(compare(ref,new,report,report)['changes'],[])
        with self.assertRaises(ValueError):
            compare(ref,new,report,dict(report,inputs_sha256='wrong'))
        with self.assertRaises(ValueError):
            compare(ref,new,report,dict(report,accounting=dict(work=dict(useful_flops=5))))
        new['phases'][0]['regions'][0]['depends']=[]
        with self.assertRaises(ValueError):
            compare(ref,new,report,report)


if __name__=='__main__':
    unittest.main()
