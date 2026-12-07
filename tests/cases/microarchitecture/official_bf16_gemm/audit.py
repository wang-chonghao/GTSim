"""Independent full-domain address/work audit and sampled numerical replay."""
import json
import numpy as np
from run import build, HERE, ROOT, Program, Profile

doc=build()
p=Program(doc,Profile(ROOT/'configs/ppu15/device.cfg',model='basic'))
coverage=np.zeros((4096,4096),dtype=np.uint8)
rng=np.random.default_rng(20261207)
# Exactly BF16-representable values; FP32 sums exact for these integer bounds.
a=rng.integers(-2,3,(4096,4096),dtype=np.int8)
b=rng.integers(-2,3,(4096,4096),dtype=np.int8)
checks=0
maximum=0
for rank in range(256):
    x,y,z=rank%2,(rank//2)%16,rank//32
    mr,nc=256*(2*z+x),256*y
    # Independent implementation of official DenseGemmScheduler mapping.
    group,inside=divmod(rank,32)
    assert (mr//256,nc//256)==(group*2+inside%2,inside//2)
    cv=doc['views']['C'];off=sum(v*w for v,w in zip(cv['shift'],[x,y,z,0,0]))
    for rr,(lo,hi) in enumerate(cv['ranges']):
        assert (lo+off,hi+off)==((mr+rr)*4096*4+nc*4,(mr+rr)*4096*4+(nc+256)*4)
    coverage[mr:mr+256,nc:nc+256]+=1
    for rr,cc in [(0,0),(0,255),(255,0),(255,255)]:
        accum=np.float32(0)
        for iteration in range(16):
            for stage in range(4):
                indices=[]
                for name,row in [('A',rr),('B',cc)]:
                    view=doc['views'][f'{name}{stage}']
                    shift=sum(v*w for v,w in zip(view['shift'],[x,y,z,iteration,0]))
                    lo,hi=view['ranges'][row]
                    idx=np.arange((lo+shift)//2,(hi+shift)//2)
                    assert len(idx)==64 and 0<=idx[0]<=idx[-1]<4096**2
                    indices.append(idx)
                av=a.ravel()[indices[0]].astype(np.float32)
                bv=b.ravel()[indices[1]].astype(np.float32)
                for j in range(4):accum+=np.dot(av[j*16:(j+1)*16],bv[j*16:(j+1)*16])
        expected=np.dot(a[mr+rr].astype(np.int64),b[nc+cc].astype(np.int64))
        maximum=max(maximum,abs(float(accum)-int(expected)));checks+=1
assert np.all(coverage==1) and maximum==0
work=p.summary()['work']
assert work['bytes:TSM']==5*1024**3
assert doc['cta']['register_bytes']==400*1024
assert doc['cta']['tsm_bytes']==256*1024
audit=dict(output_coverage_elements=4096**2,unique_writers=True,source_scheduler_mapping=True,
           sampled_numerical_outputs=checks,max_absolute_error=maximum,
           numerical_scope='All 256 output tile corners; exact BF16 integer inputs, FP32 accumulation. Not full floating-point/device validation.',
           work=work,register_bytes=doc['cta']['register_bytes'],tsm_bytes=doc['cta']['tsm_bytes'])
(HERE/'results/audit.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(audit,indent=2))
