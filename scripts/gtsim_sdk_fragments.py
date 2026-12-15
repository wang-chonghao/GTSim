"""Recover repeated register-fragment reads from Device TIR and SDK waits."""
from gtsim_region_memory import union
from gtsim_region_schema import require, BITS
from gtsim_sdk_pairs import instructions, endpoint
from gtsim_copy_waits import LOAD, operand_registers


def serial_loads(part, first):
    """Only zero waits with one outstanding vector load followed by a use."""
    rows = []
    live = None
    for n, op, args in instructions(part,1,len(part)):
        line = first+n-1
        if LOAD.fullmatch(op):
            require(not live, 'fragment loads overlap or have no consumer')
            reg, addr, size = endpoint(op,args,LOAD)
            live = dict(load=line,register=reg,address=addr,lane_bytes=size)
        elif op=='s.wait' and args=='vldcnt(0)' and live:
            require('wait' not in live, 'duplicate fragment wait')
            live['wait'] = line
        elif live and operand_registers(live['register']) & operand_registers(args):
            dst, _, sources = args.partition(',')
            regs = operand_registers(live['register'])
            require('wait' in live and op.startswith(('v.cnvt.','v.cmp.'))
                    and regs <= operand_registers(sources) and not regs & operand_registers(dst),
                    'fragment load clobbered or used without wait')
            rows.append(dict(live,consumer=line))
            live = None
        elif (not op.startswith(('v.', 'tsm.st.','s.mov.', 's.or.', 's.xor.', 's.and.',
                                 's.lop.', 's.nop','vmem.fence.blk','s.blksyn.defer','vmem.acp.commit.grp')) and
              not (op=='s.wait' and args in ('pipe_flush','vmem_fence_blk','tsmcnt(0)'))):
            raise ValueError(f'unsupported control or memory operation at {line}: {op}')
    require(rows and not live, 'incomplete fragment loads')
    return rows


def geometry(ir, spec, threads):
    """One unrolled scalar load/cast into a lane-private array. Addresses are
    relative to the first element of the tile, using the reviewed translation."""
    refs = spec['device_nodes']
    require(len(refs)==1 and threads%32==0, 'unsupported fragment geometry')
    store = ir.data(ir.data(refs[0])['body'],'tirx.BufferStore')
    cast = ir.data(store['value'],'tirx.Cast')
    load = ir.data(cast['value'],'tirx.BufferLoad')
    src = ir.data(load['indices'])
    dst = ir.data(store['indices'])
    require(not store.get('predicate') and not load.get('predicate') and len(src)==len(dst)==1
            and ir.data(ir.data(load['buffer'])['name'])==spec['source_buffer']
            and cast['dtype']==spec['output_dtype'] and load['dtype']==spec['dtype'],
            'fragment source, cast or predicate mismatch')
    axes, loops = {}, []
    for ref in ir.statements(ir.body):
        data = ir.data(ref)
        if ir.kind(ref)=='tirx.AttrStmt' and ir.data(data['attr_key'])=='thread_extent':
            it = ir.data(data['node'])
            axes[ir.data(it['thread_tag'])]=(it['var'],ir.scalar(data['value'],{}))
        if ir.kind(ref)=='tirx.For' and data['loop_var']==dst[0] and data['body']==refs[0]:
            loops.append(data)
    require(len(loops)==1 and axes['threadIdx.x'][1]==threads and
            all(n==1 for k,(_,n) in axes.items() if k in ('threadIdx.y','threadIdx.z')),
            'unknown fragment-loop or CTA layout')
    loop = loops[0]
    count = len(spec['loads'])
    bits = BITS[load['dtype']]
    require(loop['kind']==3 and not loop.get('step') and ir.scalar(loop['min'],{})==0
            and ir.scalar(loop['extent'],{})==count and bits%8==0
            and all(r['lane_bytes']*8==bits for r in spec['loads']),
            'fragment unroll or load width mismatch')
    env = {i:0 for i in ir.expressions(src[0]) if ir.kind(i)=='tirx.Var'}
    rows = []
    for i in range(count):
        env[dst[0]]=i
        row=[]
        for w in range(threads//32):
            spans=[]
            for lane in range(32):
                env[axes['threadIdx.x'][0]]=w*32+lane
                lo=ir.scalar(src[0],env)*(bits//8)
                spans.append((lo,lo+bits//8))
            row.append(union(spans))
        rows.append(row)
    first = min(a for row in rows for warp in row for a,b in warp)
    return [[[[a-first,b-first] for a,b in warp] for warp in row] for row in rows]


def lower(t, spec):
    """Preserve one independent chain per warp and the original cast."""
    ops = t['operations']
    require(t['execution']=='dag' and t['chunks']==1 and len(ops)==2,
            'expected isolated fragment read and cast')
    read, cast = ops
    require(read['kind']=='memory' and read['access']=='read' and read['path']=='kvd'
            and read['allocation']==spec['allocation'] and read['repeat']==1
            and cast.get('op')=='cast' and cast['depends']==[read['id']]
            and (cast['dtype'],cast['output_dtype'])==(spec['dtype'],spec['output_dtype']),
            'fragment consumer or path mismatch')
    start = read['ranges'][0][0]
    rows = spec['addresses']
    warps = len(rows[0])
    require(cast['elements']*cast.get('replicas',1)==len(rows)*warps*32,
            'physical cast multiplicity mismatch')
    out, all_ranges = [], []
    for i,row in enumerate(rows):
        for w,spans in enumerate(row):
            ranges=[[a+start,b+start] for a,b in spans]
            all_ranges.extend(ranges)
            out.append(dict(read,id=f'frag{i}w{w}',ranges=ranges,
                            logical_bytes=sum(b-a for a,b in ranges),
                            depends=[f'frag{i-1}w{w}'] if i else read['depends']))
    require(union(all_ranges)==union(read['ranges']) and
            sum(b-a for a,b in union(all_ranges))==read['logical_bytes'],
            'fragment unique address footprint differs from semantic tile')
    t['operations']=out+[dict(cast,depends=[x['id'] for x in out[-warps:]])]
    return dict(warps=warps,rounds=len(rows),unique_bytes=read['logical_bytes'],
                warp_request_bytes=sum(x['logical_bytes'] for x in out),
                lane_bytes=cast['elements']*cast.get('replicas',1)*BITS[spec['dtype']]//8)
