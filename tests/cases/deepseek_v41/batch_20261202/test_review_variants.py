"""Negative and accounting tests, independent of observed DeepSeek times."""
from pathlib import Path
import sys
import unittest

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.path.insert(0,str(here.parents[3]/'scripts') if len(here.parents)>3 else 'scripts')
from mask_chain import mask_windows
from fp8_review import scales


class TestReviewVariants(unittest.TestCase):
    def test_mask_restore(self):
        unit=['vmem.ld.b8 vreg1, [vreg2]', 's.wait vldcnt(0)',
              'v.cmp.lt.i16 sreg2, vreg1, 0xff','s.lop.emsk sreg7, sreg2 # 0x8',
              'v.cmp.ne.i16 sreg2, vreg1, 0x0','s.lop.emsk sreg8, sreg2 # 0x8',
              's.xor.b32 sreg2, emsk, sreg8','v.shll.b32 vreg3, vreg1, 0x17',
              's.lop.emsk sreg2, sreg2 # 0xe','s.xor.b32 emsk, emsk, sreg2',
              's.wait pipe_flush','s.or.b32 emsk, emsk, sreg2','s.or.b32 emsk, emsk, sreg7']
        self.assertEqual(mask_windows(unit*3),[(1,0)])
        for i in (1,2,4,7,10,12):
            changed=list(unit)
            changed[i]='s.nop'
            with self.assertRaises(ValueError):
                mask_windows(unit*2+changed)

    def test_scale_requests(self):
        def make(alloc,n,e,r):
            return dict(operations=[
                dict(kind='memory',id='ld',depends=[],access='read',path='kvd',allocation=alloc,
                     repeat=1,logical_bytes=n,ranges=[[40*i,40*i+1] for i in range(n)]),
                dict(kind='vector',id='c',depends=['ld'],op='cast',dtype='float8_e8m0fnu',
                     output_dtype='float32',elements=e,replicas=r)])
        left=dict(id='x',template='x',reads=['a'])
        right=dict(id='y',template='y',reads=['b'],depends=[])
        templates=dict(x=make('global3',32,32,8),y=make('global4',4,128,16))
        with self.assertRaises(ValueError):
            scales(left,right,templates,80)
        scales(left,right,templates,40)
        ops=templates['x']['operations']
        loads=[x for x in ops if x['kind']=='memory']
        self.assertEqual(len(loads),16)
        self.assertEqual(sum(x['logical_bytes'] for x in loads),72)
        self.assertEqual(len({(x['allocation'],lo) for x in loads for lo,_ in x['ranges']}),36)
        for step,x in enumerate(loads):
            self.assertEqual(x['depends'],[] if step<4 else [loads[step-4]['id']+'_decode'])
        self.assertEqual(right['depends'][0]['region'],'x')


if __name__=='__main__':
    unittest.main()
