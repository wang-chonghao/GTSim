"""Source-derived DeepGEMM BF16 NT 4096^3, PPU15 basic-model replay."""
import argparse
from copy import deepcopy
import gzip
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from gtsim_region_model import Profile, Program
from gtsim_region_runtime import Simulator
from gtsim_region_native import cache_factory


def build(unique_read=False):
    # Verified by compiling the official selector, with only ceil_div stubbed.
    m = n = k = 4096
    bm = bn = 256
    bk, stages, wm, wn = 64, 4, 64, 64
    step, period = 16, 16
    ab_bytes = 2 * (bm + bn) * bk
    read_bytes = 2 * step * (bm * (bn // wn) + bn * (bm // wm))
    if unique_read:
        read_bytes = 2 * step * (bm + bn)
    acc_bytes = bm * bn * 4
    doc = json.loads((ROOT / 'workloads/regions/gemm4096.json').read_text())
    doc.update(schema='gtsim.region.v2', memory_model='effective-byte-hierarchy',
               request_quantum_bytes=16384, grid=[2,16,8],
               provenance='DeepGEMM-for-sail 5876d9b, BF16 NT, FP32 output; manual source-derived basic DSL')
    doc['assumptions'] = [
        'A[M,K], B[N,K] contiguous BF16; C[M,N] FP32. No quantization, split-K or atomic.',
        'Official tile 256x256x64, warp tile 64x64x64, 16 warps, four AIU stages, two register fragment buffers.',
        'M-pair swizzle represented exactly by grid axes [M-in-pair,N,M-pair]. 39 persistent CTAs expanded into 256 serial tile tasks; rank modulo 39 fixed placement.',
        'Per-warp S2R loads charge repeated operand bytes to the configured shared TSM port. No undocumented cross-warp multicast or special ldmatrix bandwidth assumed.',
        'Warp issue order and barrier instruction overhead are abstracted; RAW, accumulator and double-buffer reuse dependencies retained at K=16 aggregate boundaries.',
        'Register budget = exact source fragment arrays + 16 KiB control allowance; no compiled register/spill report.',
        'Final unused cross-tile register prefetch omitted. No persistent next-output prologue overlap at K=4096, matching source gate.',
        'Cold caches; hardware parameters unchanged. Native kernel not compiled or run on PPU.',
    ]
    if unique_read:
        doc['assumptions'].append('DIAGNOSTIC ONLY: ideal cross-warp read reuse; not the source instruction byte count.')
    def alloc(storage, size):
        return dict(storage=storage, bytes=size, slots=1, lane_stride=0)
    source_reg_bytes = 2 * 16 * (4+4) * 4 * 32 * 4
    doc['cta'].update(warps=16, register_bytes=acc_bytes+source_reg_bytes+16384,
                      tsm_bytes=stages*ab_bytes, source='source fragment arrays plus control allowance')
    doc['allocations'] = dict(A=alloc('global',m*k*2),B=alloc('global',n*k*2),C=alloc('global',m*n*4),
                              ab=alloc('tsm',stages*ab_bytes),acc=alloc('register',acc_bytes),
                              operands=alloc('register',source_reg_bytes))
    doc['views'] = dict(acc=dict(allocation='acc',offset=0,shape=[bm,bn],dtype='float32'))
    init = deepcopy(doc['templates'][0]); init['operations'][0]['elements']=bm*bn
    templates=[init]; regions=[]
    def edge(name,distance,view,reason):
        e=dict(region=name,distance=distance,lanes='same',view=view,event='complete',reason=reason)
        if distance:e['initial']='ready'
        return e
    def previous(index, prefix, view, reason):
        return edge(f'{prefix}{index % period}', int(index < 0), view, reason)
    for s in range(stages):
        av=f'ab{s}'
        doc['views'][av]=dict(allocation='ab',offset=s*ab_bytes,shape=[ab_bytes//2],dtype='bfloat16')
        ops=[]
        for name,height,shift in [('A',bm,[bm*k*2,0,2*bm*k*2,period*step*2,0]),
                                   ('B',bn,[0,bn*k*2,0,period*step*2,0])]:
            ranges=[[r*k*2+s*bk*2,r*k*2+(s+1)*bk*2] for r in range(height)]
            doc['views'][f'{name}{s}']=dict(allocation=name,offset=0,shape=[height,bk],dtype='bfloat16',ranges=ranges,shift=shift)
            ops.append(dict(id=name,kind='memory',access='read',allocation=name,ranges=ranges,shift=shift,path='l2'))
            ops.append(dict(id=f'write_{name}',kind='port',port='TSM',bytes=height*bk*2,depends=[name]))
        templates.append(dict(id=f'fetch{s}',view=av,chunks=1,execution='dag',operations=ops))
        # Source issues refill after MMA step BK/16-2, whose next fragment is already read.
        regions.append(dict(id=f'load{s}',template=f'fetch{s}',reads=[f'A{s}',f'B{s}'],writes=[av],
                            depends=[edge(f'mma{s*4+2}',1,av,'source refill issue point after penultimate MMA'),
                                     edge(f'read{s*4+3}',1,av,'last fragment read releases the reused TSM slot')]))
    for j in range(period):
        av=f'ab{j//4}'; rv=f'r{j%2}'
        doc['views'][rv]=dict(allocation='operands',offset=(j%2)*source_reg_bytes//2,shape=[source_reg_bytes//4],dtype='bfloat16')
        templates.append(dict(id=f'read{j}',view=rv,chunks=1,execution='dag',
                              operations=[dict(id='s2r',kind='port',port='TSM',bytes=read_bytes)]))
        regions.append(dict(id=f'read{j}',template=f'read{j}',reads=[av],writes=[rv],depends=[
            edge(f'load{j//4}',0,av,'current TSM stage arrived'),
            previous(j-2,'mma',rv,'ping-pong fragment buffer consumer completed'),
            previous(j-1,'read',av,'ordered S2R issue abstraction')]))
        templates.append(dict(id=f'cube{j}',view='acc',chunks=1,execution='dag',
                              operations=[dict(id='cube',kind='cube',dtype='bfloat16',mnk=[bm,bn,step])]))
        regions.append(dict(id=f'mma{j}',template=f'cube{j}',reads=[rv,'acc'],writes=['acc'],depends=[
            edge(f'read{j}',0,rv,'operands ready'),previous(j-1,'mma','acc','K-ordered accumulator feedback')]))
    cr=[[r*n*4,r*n*4+bn*4] for r in range(bm)]
    cs=[bm*n*4,bn*4,2*bm*n*4,0,0]
    doc['views']['C']=dict(allocation='C',offset=0,shape=[bm,bn],dtype='float32',ranges=cr,shift=cs)
    templates.append(dict(id='store',view='C',chunks=1,execution='dag',operations=[
        dict(id='write',kind='memory',access='write',allocation='C',ranges=cr,shift=cs,path='kvd')]))
    for template in templates:
        template.setdefault('evidence','Archived official source mainloop and scheduler; see README for aggregation boundaries')
    doc['templates']=templates
    doc['phases'][1].update(iterations=k//(period*step),window_kind='software',regions=regions)
    doc['phases'][2]['regions'][0]['writes']=['C']
    return doc


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cache-library',type=Path)
    p.add_argument('--unique-read',action='store_true')
    p.add_argument('--validate-only',action='store_true')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    profile_path=a.output/'device.cfg'
    profile_path.write_bytes((ROOT/'configs/ppu15/device.cfg').read_bytes())
    profile=Profile(profile_path,model='basic');doc=build(a.unique_read)
    raw=json.dumps(doc,indent=2);(a.output/'gemm.region.json').write_text(raw)
    program=Program(doc,profile)
    assert not program.register_budget['capped'] and program.residency==1
    work=program.summary()['work']
    assert work['useful_flops']==2*4096**3
    assert work['requested_bytes:read']==1024**3
    assert work['requested_bytes:write']==64*1024**2
    placement=[i%39 for i in range(256)]
    (a.output/'placement.json').write_text(json.dumps(placement))
    if a.validate_only:
        print(json.dumps(program.summary(),indent=2));return
    begin=perf_counter()
    def progress(done,cycles,events):
        if done%16==0 or done==256:
            msg=dict(completed=done,cycles=cycles,events=events,host_seconds=perf_counter()-begin)
            (a.output/'progress.json').write_text(json.dumps(msg));print(json.dumps(msg),flush=True)
    with gzip.open(a.output/'trace.jsonl.gz','wt',encoding='utf-8') as f:
        sim=Simulator(program,cache_factory=cache_factory(a.cache_library) if a.cache_library else None,
                      cta_placement=placement,progress=progress,trace=lambda e:f.write(json.dumps(e)+'\n'),trace_ctas=[0,39,234])
        result=sim.run()
    assert sim.admitted_placement==dict(enumerate(placement))
    cube=sum(v for key,v in result['physical_service_cycles'].items() if key.endswith(':CUBE'))
    result['experiment']=dict(host_seconds=perf_counter()-begin,cube_busy=cube/(39*result['cycles']),
                              dsl_sha256=hashlib.sha256(raw.encode()).hexdigest(),unique_read_diagnostic=a.unique_read)
    (a.output/'report.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(dict(microseconds=result['microseconds'],**result['experiment'])),flush=True)


if __name__=='__main__':main()
