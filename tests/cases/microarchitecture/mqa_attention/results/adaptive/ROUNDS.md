# MQA 逐轮优化记录

硬件及算子契约固定。父方案、生成命令、DSL 哈希和回执均保留。

## r1: bv
父方案：build\mqa-attention\adaptive\control (44.917078 us)

bv_64: 46.319354; bv_256: 58.060429

## r2: q_slots
父方案：build\mqa-attention\adaptive\control (44.917078 us)

q_slots_8: 49.627924; q_slots_16: 54.331452

## r3: v_slots
父方案：build\mqa-attention\adaptive\control (44.917078 us)

v_slots_1: 46.850726

## r4: out_slots
父方案：build\mqa-attention\adaptive\r3\v_slots_1 (46.850726 us)

out_slots_1: 49.852542

## r5: k_slots
父方案：build\mqa-attention\adaptive\control (44.917078 us)

k_slots_2: 49.612666; k_slots_8: 47.057008

## r6: q_slots
父方案：build\mqa-attention\adaptive\control (44.917078 us)

q_slots_1: 55.973173; q_slots_2: 46.098614

## r7: bm
父方案：build\mqa-attention\adaptive\control (44.917078 us)

bm_64: 47.169199; bm_256: 52.704263

## r8: bk
父方案：build\mqa-attention\adaptive\control (44.917078 us)

bk_16: 45.511677; bk_64: 45.674056

## r9: row_groups
父方案：build\mqa-attention\adaptive\control (44.917078 us)

row_groups_2: 48.196955

## r10: reduce_lanes
父方案：build\mqa-attention\adaptive\control (44.917078 us)

reduce_lanes_16: 44.132486; reduce_lanes_8: 42.509247

## r11: reduce_lanes
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)

reduce_lanes_4: 43.874203

## r12: bk
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)

bk_16: 42.686925; bk_64: 43.038706

## r13: bm
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Retest CTA row count after softmax changed to 8 lanes per row: K/V reuse versus residency and grid tail.
bm_64: 48.860866; bm_256: 48.66734

## r14: bv
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Retest P reuse versus output-register residency after reducing softmax cost.
bv_64: 43.831991; bv_256: 52.797116

## r15: preload_v
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Separate K/V buffers to overlap V preload with QK while charging all extra TSM.
preload_v_1: 44.619848

## r16: v_slots
父方案：build\mqa-attention\adaptive\r15\preload_v_1 (44.619848 us)
Keep independent early V ring but throttle to one column tile; test whether reduced preload contention offsets less lookahead.
v_slots_1: 46.591934

## r17: q_slots
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Return to overlay winner; tune Q lookahead around four slots after softmax throughput changed.
q_slots_2: 44.168233; q_slots_6: 45.910066

## r18: qk_read_window
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Throttle only QK TSM-read scheduling, not hardware outstanding capacity or global preload, to reduce service competition.
qk_read_window_1: 45.990287; qk_read_window_2: 44.19145

## r19: ordered_pv
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Gate the next PV operand read on prior PV completion instead of prior read completion; test final-stage service contention.
ordered_pv_0: 43.406747

## r20: out_slots
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Retest output register reuse stalls versus residency with reduced softmax register footprint.
out_slots_1: 45.175269; out_slots_3: 49.677446

## r21: k_slots
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Tune K lookahead inside unchanged K/V overlay capacity to isolate scheduling from capacity.
k_slots_3: 46.510374; k_slots_6: 43.498562

## r22: reduce_lanes
父方案：build\mqa-attention\adaptive\r10\reduce_lanes_8 (42.509247 us)
Explore remaining subgroup sizes with all local reduction operations charged; test less shuffle versus longer local reductions.
reduce_lanes_2: 43.494253; reduce_lanes_1: 43.445873
