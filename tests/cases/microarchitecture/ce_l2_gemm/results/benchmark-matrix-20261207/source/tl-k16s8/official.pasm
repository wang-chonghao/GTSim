kernel.hgbin:	file format ELF64-ppu

ELF FILE 1:


Disassembly of section .text.kernel.kernel_kernel:

0000000000000000 <kernel_kernel>:
       0: 00 00 00 00 20 40 80 56      	v.mov.alllane.b32	vreg1, 0x0
       8: 00 00 00 00 20 80 80 56      	v.mov.alllane.b32	vreg2, 0x0
      10: 00 00 00 00 20 c0 00 50      	v.mov.b32	vreg3, 0x0
      18: 00 00 00 00 00 09 c1 57      	v.tid.init	vreg4, sreg[36:37]
      20: 14 00 00 00 e0 09 81 28      	s.shll.b32	sreg4, sreg39, 0x14
      28: ff 0f 00 00 20 41 01 9a      	v.and.b32	vreg5, vreg4, 0xfff
      30: 00 00 00 00 00 02 03 1a      	s.mov.b64	sreg[12:13], sreg[8:9]
      38: 01 00 00 00 61 01 01 a2      	v.shrl.b32	vreg4, vreg5.reuse, 0x1
      40: 03 00 00 00 60 c1 81 a2      	v.shll.b32	vreg7, vreg5, 0x3
      48: 0c 00 00 00 20 81 81 a2      	v.shll.b32	vreg6, vreg4, 0xc
      50: 08 00 00 00 e0 c1 01 9a      	v.and.b32	vreg7, vreg7, 0x8
      58: 09 00 00 00 60 01 c2 aa      	v.mulw.u32.u16	vreg8, vreg5, 0x9
      60: 80 ff 41 03 00 81 41 67      	v.lop3.b32	vreg6, sreg4, vreg6, vreg7 # 0xfe
      68: 04 00 00 00 20 c1 a1 a2      	v.shll.b32	vreg135, vreg4, 0x4
      70: 08 00 00 00 20 02 22 9a      	v.and.b32	vreg136, vreg8, 0x8
      78: 05 00 00 00 60 41 02 a2      	v.shrl.b32	vreg9, vreg5, 0x5
      80: 00 00 00 c4 c0 a1 43 9a      	v.or.b32	vreg14, vreg135, vreg136
      88: c8 80 00 00 a4 81 02 c9      	vmem.ld.b32x4.sign	vreg[10:13], [0x0 + vreg6 * 0x2] @sreg[6:7]
      90: 02 00 00 00 20 c0 01 50      	v.mov.b32	vreg7, 0x2
      98: 20 00 00 00 60 c2 40 b8      	v.mov.v2s	sreg3, vreg9, 0x20
      a0: 00 80 81 83 80 01 42 65      	v.madw.i64.i32	vreg[8:9], vreg6, vreg7, sreg[6:7]
      a8: 01 00 00 00 a0 c3 81 a2      	v.shll.b32	vreg7, vreg14, 0x1
      b0: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
      b8: 09 00 00 00 a0 49 81 28      	s.shll.b32	sreg5, sreg38, 0x9
      c0: 08 80 00 00 e0 40 c8 2f      	s.cmp.lt.i32	sreg2, sreg3, 0x8
      c8: 07 c0 00 00 e0 40 d0 2f      	s.cmp.gt.i32	sreg3, sreg3, 0x7
      d0: 00 00 80 03 00 fe 41 82      	v.add.i32	vreg7, c0x0, vreg7
      d8: ff ff 01 00 60 43 03 26      	s.and.b32	sreg13, sreg13, 0x1ffff
      e0: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
      e8: 08 80 00 00 a0 83 02 ed      	tsm.st.b32x4	vreg[10:13], [0x0 + vreg14 * 0x2]
      f0: 00 00 00 00 00 00 00 08      	s.nop
      f8: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     100: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     108: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     110: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     118: 14 00 00 20 20 c0 00 09      	s.cbr.nz	sreg3, 0x14 <BB0_2>
     120: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     128: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     130: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     138: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     140: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     148: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     150: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     158: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     160: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     168: 00 00 00 07 40 42 42 20      	s.add.i32	sreg9, sreg9, sreg14
     170: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     178: 00 00 80 04 00 7e 42 20      	s.add.i32	sreg9, c0x0, sreg9
     180: 00 00 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x10000
     188: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     190: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     198: 03 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x3
     1a0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     1a8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     1b0: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     1b8: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

00000000000001c0 <BB0_2>:
     1c0: 00 21 00 02 a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0x20] @vreg[8:9]
     1c8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     1d0: 00 00 00 00 00 00 00 08      	s.nop
     1d8: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     1e0: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     1e8: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     1f0: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     1f8: 08 40 00 84 e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x840 + vreg7 * 0x1]
     200: 00 00 00 00 00 00 00 08      	s.nop
     208: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     210: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     218: 16 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x16 <BB0_4>
     220: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     228: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
     230: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     238: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     240: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     248: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     250: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     258: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     260: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     268: 00 00 80 04 80 43 42 20      	s.add.i32	sreg9, sreg14, sreg9
     270: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     278: 00 00 00 7c 40 42 42 20      	s.add.i32	sreg9, sreg9, c0x0
     280: 00 20 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x12000
     288: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     290: 03 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x3
     298: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     2a0: 10 00 00 00 e0 80 43 20      	s.add.i32	sreg14, sreg3, 0x10
     2a8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     2b0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     2b8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     2c0: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     2c8: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

00000000000002d0 <BB0_4>:
     2d0: 00 21 00 04 a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0x40] @vreg[8:9]
     2d8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     2e0: 00 00 00 00 00 00 00 08      	s.nop
     2e8: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     2f0: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     2f8: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     300: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     308: 08 40 00 88 e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x880 + vreg7 * 0x1]
     310: 00 00 00 00 00 00 00 08      	s.nop
     318: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     320: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     328: 16 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x16 <BB0_6>
     330: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     338: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
     340: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     348: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     350: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     358: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     360: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     368: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     370: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     378: 00 00 80 04 80 43 42 20      	s.add.i32	sreg9, sreg14, sreg9
     380: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     388: 00 00 00 7c 40 42 42 20      	s.add.i32	sreg9, sreg9, c0x0
     390: 00 40 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x14000
     398: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     3a0: 03 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x3
     3a8: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     3b0: 20 00 00 00 e0 80 43 20      	s.add.i32	sreg14, sreg3, 0x20
     3b8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     3c0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     3c8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     3d0: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     3d8: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

00000000000003e0 <BB0_6>:
     3e0: 00 21 00 06 a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0x60] @vreg[8:9]
     3e8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     3f0: 00 00 00 00 00 00 00 08      	s.nop
     3f8: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     400: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     408: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     410: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     418: 08 40 00 8c e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x8c0 + vreg7 * 0x1]
     420: 00 00 00 00 00 00 00 08      	s.nop
     428: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     430: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     438: 16 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x16 <BB0_8>
     440: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     448: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
     450: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     458: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     460: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     468: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     470: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     478: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     480: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     488: 00 00 80 04 80 43 42 20      	s.add.i32	sreg9, sreg14, sreg9
     490: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     498: 00 00 00 7c 40 42 42 20      	s.add.i32	sreg9, sreg9, c0x0
     4a0: 00 60 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x16000
     4a8: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     4b0: 03 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x3
     4b8: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     4c0: 30 00 00 00 e0 80 43 20      	s.add.i32	sreg14, sreg3, 0x30
     4c8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     4d0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     4d8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     4e0: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     4e8: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

00000000000004f0 <BB0_8>:
     4f0: 00 21 00 08 a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0x80] @vreg[8:9]
     4f8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     500: 00 00 00 00 00 00 00 08      	s.nop
     508: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     510: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     518: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     520: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     528: 08 40 00 90 e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x900 + vreg7 * 0x1]
     530: 00 00 00 00 00 00 00 08      	s.nop
     538: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     540: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     548: 16 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x16 <BB0_10>
     550: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     558: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
     560: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     568: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     570: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     578: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     580: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     588: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     590: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     598: 00 00 80 04 80 43 42 20      	s.add.i32	sreg9, sreg14, sreg9
     5a0: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     5a8: 00 00 00 7c 40 42 42 20      	s.add.i32	sreg9, sreg9, c0x0
     5b0: 00 80 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x18000
     5b8: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     5c0: 03 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x3
     5c8: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     5d0: 40 00 00 00 e0 80 43 20      	s.add.i32	sreg14, sreg3, 0x40
     5d8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     5e0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     5e8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     5f0: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     5f8: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

0000000000000600 <BB0_10>:
     600: 00 21 00 0a a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0xa0] @vreg[8:9]
     608: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     610: 00 00 00 00 00 00 00 08      	s.nop
     618: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     620: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     628: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     630: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     638: 08 40 00 94 e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x940 + vreg7 * 0x1]
     640: 00 00 00 00 00 00 00 08      	s.nop
     648: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     650: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     658: 16 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x16 <BB0_12>
     660: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     668: 00 00 00 00 20 40 05 18      	s.mov.b32	sreg21, 0x0
     670: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     678: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     680: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     688: 05 02 00 00 e0 00 02 2e      	s.bfe.b32	sreg8, sreg3, 0x205
     690: 07 00 00 00 e0 c0 40 28      	s.shra.i32	sreg3, sreg3, 0x7
     698: 0a 00 00 00 20 42 82 28      	s.shll.b32	sreg9, sreg8, 0xa
     6a0: 09 00 00 00 e0 80 83 28      	s.shll.b32	sreg14, sreg3, 0x9
     6a8: 00 00 80 04 80 43 42 20      	s.add.i32	sreg9, sreg14, sreg9
     6b0: 01 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x1
     6b8: 00 00 00 7c 40 42 42 20      	s.add.i32	sreg9, sreg9, c0x0
     6c0: 00 a0 01 00 60 42 42 20      	s.add.i32	sreg9, sreg9, 0x1a000
     6c8: 07 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x7
     6d0: 03 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x3
     6d8: 00 00 80 02 00 02 44 26      	s.or.b32	sreg16, sreg8, sreg5
     6e0: 50 00 00 00 e0 80 43 20      	s.add.i32	sreg14, sreg3, 0x50
     6e8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     6f0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     6f8: 00 00 00 02 20 80 05 18      	s.mov.b32	sreg22, 0x2000000
     700: 07 00 00 00 20 00 05 18      	s.mov.b32	sreg20, 0x7
     708: 81 01 02 14 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[20:27]

0000000000000710 <BB0_12>:
     710: 00 21 00 0c a0 82 02 c9      	vmem.ld.b32x4	vreg[10:13], [0xc0] @vreg[8:9]
     718: 20 00 00 00 60 c1 40 b8      	v.mov.v2s	sreg3, vreg5, 0x20
     720: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     728: 00 00 00 00 00 00 00 08      	s.nop
     730: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     738: 05 02 00 00 e0 c0 03 2e      	s.bfe.b32	sreg15, sreg3, 0x205
     740: 07 00 00 00 e0 80 43 28      	s.shra.i32	sreg14, sreg3, 0x7
     748: 0a 00 00 00 e0 03 82 28      	s.shll.b32	sreg8, sreg15, 0xa
     750: 09 00 00 00 a0 43 82 28      	s.shll.b32	sreg9, sreg14, 0x9
     758: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     760: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     768: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     770: 08 40 00 98 e0 81 02 ed      	tsm.st.b32x4	vreg[10:13], [0x980 + vreg7 * 0x1]
     778: 00 00 00 00 00 00 00 08      	s.nop
     780: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     788: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     790: 12 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0x12 <BB0_14>
     798: 00 00 00 04 40 02 44 20      	s.add.i32	sreg16, sreg9, sreg8
     7a0: 01 00 00 00 20 04 84 28      	s.shll.b32	sreg16, sreg16, 0x1
     7a8: 00 00 00 7c 00 04 44 20      	s.add.i32	sreg16, sreg16, c0x0
     7b0: 03 00 00 00 a0 03 85 28      	s.shll.b32	sreg20, sreg14, 0x3
     7b8: 00 c0 01 00 20 44 45 20      	s.add.i32	sreg21, sreg16, 0x1c000
     7c0: 07 00 00 00 e0 c3 83 28      	s.shll.b32	sreg15, sreg15, 0x7
     7c8: 00 00 80 02 c0 03 44 26      	s.or.b32	sreg16, sreg15, sreg5
     7d0: 00 00 00 00 20 40 06 18      	s.mov.b32	sreg25, 0x0
     7d8: 60 00 00 00 20 85 43 20      	s.add.i32	sreg14, sreg20, 0x60
     7e0: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     7e8: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     7f0: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     7f8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
     800: 00 00 00 00 40 85 3c 18      	s.mov.b32	x0, sreg21
     808: 00 00 00 02 20 80 06 18      	s.mov.b32	sreg26, 0x2000000
     810: 07 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x7
     818: 81 01 02 18 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[24:31]
     820: 07 00 00 30 20 00 00 09      	s.cbr	0x7 <BB0_15>

0000000000000828 <BB0_14>:
     828: 07 00 00 00 e0 c3 83 28      	s.shll.b32	sreg15, sreg15, 0x7
     830: 00 00 80 02 c0 03 44 26      	s.or.b32	sreg16, sreg15, sreg5
     838: 03 00 00 00 a0 03 85 28      	s.shll.b32	sreg20, sreg14, 0x3
     840: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
     848: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
     850: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
     858: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff

0000000000000860 <BB0_15>:
     860: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     868: 04 00 00 00 61 01 82 a2      	v.shll.b32	vreg8, vreg5.reuse, 0x4
     870: 04 00 00 00 61 41 02 a2      	v.shrl.b32	vreg9, vreg5.reuse, 0x4
     878: 02 00 00 00 61 81 02 a2      	v.shrl.b32	vreg10, vreg5.reuse, 0x2
     880: 05 00 00 00 60 c1 81 a2      	v.shll.b32	vreg7, vreg5, 0x5
     888: 00 00 00 85 40 42 42 82      	v.add.i32	vreg9, vreg9, vreg10
     890: 00 00 00 88 00 02 02 42      	v.cnvt.u32.u8	vreg8, vreg8
     898: 00 0c 00 00 20 40 01 18      	s.mov.b32	sreg5, 0xc00
     8a0: 80 3a c2 03 40 c1 41 67      	v.lop3.b32	vreg7, sreg5, vreg7, vreg8 # 0xea
     8a8: 03 00 00 00 60 42 82 a2      	v.shll.b32	vreg9, vreg9, 0x3
     8b0: 08 00 00 00 20 40 01 18      	s.mov.b32	sreg5, 0x8
     8b8: 80 fa c1 04 40 81 61 67      	v.lop3.b32	vreg134, sreg5, vreg9, vreg7 # 0xea
     8c0: 70 00 00 00 a0 81 41 9a      	v.or.b32	vreg6, vreg6, 0x70
     8c8: 02 00 00 00 20 c0 01 50      	v.mov.b32	vreg7, 0x2
     8d0: 03 00 00 00 e0 40 81 28      	s.shll.b32	sreg5, sreg3, 0x3
     8d8: 00 80 81 83 80 81 22 65      	v.madw.u64.u32	vreg[138:139], vreg6, vreg7, sreg[6:7]
     8e0: 00 00 80 04 00 02 42 20      	s.add.i32	sreg8, sreg8, sreg9
     8e8: 00 fc ff ff 60 41 02 26      	s.and.b32	sreg9, sreg5, 0xfffffc00
     8f0: 70 00 00 00 20 05 45 20      	s.add.i32	sreg20, sreg20, 0x70
     8f8: 00 00 00 00 20 40 06 18      	s.mov.b32	sreg25, 0x0
     900: 00 70 00 00 20 80 01 18      	s.mov.b32	sreg6, 0x7000
     908: 00 00 00 00 20 80 15 50      	v.mov.b32	vreg86, 0x0
     910: 00 00 00 02 20 80 06 18      	s.mov.b32	sreg26, 0x2000000
     918: 07 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x7
     920: 01 00 10 00 20 c0 01 18      	s.mov.b32	sreg7, 0x100001
     928: 00 00 00 00 20 c0 15 50      	v.mov.b32	vreg87, 0x0
     930: 00 00 00 00 20 00 16 50      	v.mov.b32	vreg88, 0x0
     938: 00 00 00 00 20 40 16 50      	v.mov.b32	vreg89, 0x0
     940: 00 00 00 00 20 80 16 50      	v.mov.b32	vreg90, 0x0
     948: 00 00 00 00 20 c0 16 50      	v.mov.b32	vreg91, 0x0
     950: 00 00 00 00 20 00 17 50      	v.mov.b32	vreg92, 0x0
     958: 00 00 00 00 20 40 17 50      	v.mov.b32	vreg93, 0x0
     960: 00 00 00 00 20 80 1b 50      	v.mov.b32	vreg110, 0x0
     968: 00 00 00 00 20 c0 1b 50      	v.mov.b32	vreg111, 0x0
     970: 00 00 00 00 20 00 1c 50      	v.mov.b32	vreg112, 0x0
     978: 00 00 00 00 20 40 1c 50      	v.mov.b32	vreg113, 0x0
     980: 00 00 00 00 20 80 1c 50      	v.mov.b32	vreg114, 0x0
     988: 00 00 00 00 20 c0 1c 50      	v.mov.b32	vreg115, 0x0
     990: 00 00 00 00 20 00 1d 50      	v.mov.b32	vreg116, 0x0
     998: 00 00 00 00 20 40 1d 50      	v.mov.b32	vreg117, 0x0
     9a0: 00 00 00 00 20 80 1d 50      	v.mov.b32	vreg118, 0x0
     9a8: 00 00 00 00 20 c0 1d 50      	v.mov.b32	vreg119, 0x0
     9b0: 00 00 00 00 20 00 1e 50      	v.mov.b32	vreg120, 0x0
     9b8: 00 00 00 00 20 40 1e 50      	v.mov.b32	vreg121, 0x0
     9c0: 00 00 00 00 20 80 1e 50      	v.mov.b32	vreg122, 0x0
     9c8: 00 00 00 00 20 c0 1e 50      	v.mov.b32	vreg123, 0x0
     9d0: 00 00 00 00 20 00 1f 50      	v.mov.b32	vreg124, 0x0
     9d8: 00 00 00 00 20 40 1f 50      	v.mov.b32	vreg125, 0x0
     9e0: 00 00 00 00 20 80 1f 50      	v.mov.b32	vreg126, 0x0
     9e8: 00 00 00 00 20 c0 1f 50      	v.mov.b32	vreg127, 0x0
     9f0: 00 00 00 00 20 00 20 50      	v.mov.b32	vreg128, 0x0
     9f8: 00 00 00 00 20 40 20 50      	v.mov.b32	vreg129, 0x0
     a00: 00 00 00 00 20 80 20 50      	v.mov.b32	vreg130, 0x0
     a08: 00 00 00 00 20 c0 20 50      	v.mov.b32	vreg131, 0x0
     a10: 00 00 00 00 20 00 21 50      	v.mov.b32	vreg132, 0x0
     a18: 00 00 00 00 20 40 21 50      	v.mov.b32	vreg133, 0x0
     a20: 00 00 00 00 20 80 19 50      	v.mov.b32	vreg102, 0x0
     a28: 00 00 00 00 20 c0 19 50      	v.mov.b32	vreg103, 0x0
     a30: 00 00 00 00 20 00 1a 50      	v.mov.b32	vreg104, 0x0
     a38: 00 00 00 00 20 40 1a 50      	v.mov.b32	vreg105, 0x0
     a40: 00 00 00 00 20 80 1a 50      	v.mov.b32	vreg106, 0x0
     a48: 00 00 00 00 20 c0 1a 50      	v.mov.b32	vreg107, 0x0
     a50: 00 00 00 00 20 00 1b 50      	v.mov.b32	vreg108, 0x0
     a58: 00 00 00 00 20 40 1b 50      	v.mov.b32	vreg109, 0x0
     a60: 00 00 00 00 20 80 17 50      	v.mov.b32	vreg94, 0x0
     a68: 00 00 00 00 20 c0 17 50      	v.mov.b32	vreg95, 0x0
     a70: 00 00 00 00 20 00 18 50      	v.mov.b32	vreg96, 0x0
     a78: 00 00 00 00 20 40 18 50      	v.mov.b32	vreg97, 0x0
     a80: 00 00 00 00 20 80 18 50      	v.mov.b32	vreg98, 0x0
     a88: 00 00 00 00 20 c0 18 50      	v.mov.b32	vreg99, 0x0
     a90: 00 00 00 00 20 00 19 50      	v.mov.b32	vreg100, 0x0
     a98: 00 00 00 00 20 40 19 50      	v.mov.b32	vreg101, 0x0
     aa0: 00 00 00 00 20 80 13 50      	v.mov.b32	vreg78, 0x0
     aa8: 00 00 00 00 20 c0 13 50      	v.mov.b32	vreg79, 0x0
     ab0: 00 00 00 00 20 00 14 50      	v.mov.b32	vreg80, 0x0
     ab8: 00 00 00 00 20 40 14 50      	v.mov.b32	vreg81, 0x0
     ac0: 00 00 00 00 20 80 14 50      	v.mov.b32	vreg82, 0x0
     ac8: 00 00 00 00 20 c0 14 50      	v.mov.b32	vreg83, 0x0
     ad0: 00 00 00 00 20 00 15 50      	v.mov.b32	vreg84, 0x0
     ad8: 00 00 00 00 20 40 15 50      	v.mov.b32	vreg85, 0x0
     ae0: 00 00 00 00 20 80 0f 50      	v.mov.b32	vreg62, 0x0
     ae8: 00 00 00 00 20 c0 0f 50      	v.mov.b32	vreg63, 0x0
     af0: 00 00 00 00 20 00 10 50      	v.mov.b32	vreg64, 0x0
     af8: 00 00 00 00 20 40 10 50      	v.mov.b32	vreg65, 0x0
     b00: 00 00 00 00 20 80 10 50      	v.mov.b32	vreg66, 0x0
     b08: 00 00 00 00 20 c0 10 50      	v.mov.b32	vreg67, 0x0
     b10: 00 00 00 00 20 00 11 50      	v.mov.b32	vreg68, 0x0
     b18: 00 00 00 00 20 40 11 50      	v.mov.b32	vreg69, 0x0
     b20: 00 00 00 00 20 80 0d 50      	v.mov.b32	vreg54, 0x0
     b28: 00 00 00 00 20 c0 0d 50      	v.mov.b32	vreg55, 0x0
     b30: 00 00 00 00 20 00 0e 50      	v.mov.b32	vreg56, 0x0
     b38: 00 00 00 00 20 40 0e 50      	v.mov.b32	vreg57, 0x0
     b40: 00 00 00 00 20 80 0e 50      	v.mov.b32	vreg58, 0x0
     b48: 00 00 00 00 20 c0 0e 50      	v.mov.b32	vreg59, 0x0
     b50: 00 00 00 00 20 00 0f 50      	v.mov.b32	vreg60, 0x0
     b58: 00 00 00 00 20 40 0f 50      	v.mov.b32	vreg61, 0x0
     b60: 00 00 00 00 20 80 0b 50      	v.mov.b32	vreg46, 0x0
     b68: 00 00 00 00 20 c0 0b 50      	v.mov.b32	vreg47, 0x0
     b70: 00 00 00 00 20 00 0c 50      	v.mov.b32	vreg48, 0x0
     b78: 00 00 00 00 20 40 0c 50      	v.mov.b32	vreg49, 0x0
     b80: 00 00 00 00 20 80 0c 50      	v.mov.b32	vreg50, 0x0
     b88: 00 00 00 00 20 c0 0c 50      	v.mov.b32	vreg51, 0x0
     b90: 00 00 00 00 20 00 0d 50      	v.mov.b32	vreg52, 0x0
     b98: 00 00 00 00 20 40 0d 50      	v.mov.b32	vreg53, 0x0
     ba0: 00 00 00 00 20 80 07 50      	v.mov.b32	vreg30, 0x0
     ba8: 00 00 00 00 20 c0 07 50      	v.mov.b32	vreg31, 0x0
     bb0: 00 00 00 00 20 00 08 50      	v.mov.b32	vreg32, 0x0
     bb8: 00 00 00 00 20 40 08 50      	v.mov.b32	vreg33, 0x0
     bc0: 00 00 00 00 20 80 08 50      	v.mov.b32	vreg34, 0x0
     bc8: 00 00 00 00 20 c0 08 50      	v.mov.b32	vreg35, 0x0
     bd0: 00 00 00 00 20 00 09 50      	v.mov.b32	vreg36, 0x0
     bd8: 00 00 00 00 20 40 09 50      	v.mov.b32	vreg37, 0x0
     be0: 00 00 00 00 20 80 05 50      	v.mov.b32	vreg22, 0x0
     be8: 00 00 00 00 20 c0 05 50      	v.mov.b32	vreg23, 0x0
     bf0: 00 00 00 00 20 00 06 50      	v.mov.b32	vreg24, 0x0
     bf8: 00 00 00 00 20 40 06 50      	v.mov.b32	vreg25, 0x0
     c00: 00 00 00 00 20 80 06 50      	v.mov.b32	vreg26, 0x0
     c08: 00 00 00 00 20 c0 06 50      	v.mov.b32	vreg27, 0x0
     c10: 00 00 00 00 20 00 07 50      	v.mov.b32	vreg28, 0x0
     c18: 00 00 00 00 20 40 07 50      	v.mov.b32	vreg29, 0x0
     c20: 00 00 00 00 20 80 01 50      	v.mov.b32	vreg6, 0x0
     c28: 00 00 00 00 20 c0 01 50      	v.mov.b32	vreg7, 0x0
     c30: 00 00 00 00 20 00 02 50      	v.mov.b32	vreg8, 0x0
     c38: 00 00 00 00 20 40 02 50      	v.mov.b32	vreg9, 0x0
     c40: 00 00 00 00 20 80 02 50      	v.mov.b32	vreg10, 0x0
     c48: 00 00 00 00 20 c0 02 50      	v.mov.b32	vreg11, 0x0
     c50: 00 00 00 00 20 00 03 50      	v.mov.b32	vreg12, 0x0
     c58: 00 00 00 00 20 40 03 50      	v.mov.b32	vreg13, 0x0
     c60: 00 00 00 00 20 80 03 50      	v.mov.b32	vreg14, 0x0
     c68: 00 00 00 00 20 c0 03 50      	v.mov.b32	vreg15, 0x0
     c70: 00 00 00 00 20 00 04 50      	v.mov.b32	vreg16, 0x0
     c78: 00 00 00 00 20 40 04 50      	v.mov.b32	vreg17, 0x0
     c80: 00 00 00 00 20 80 04 50      	v.mov.b32	vreg18, 0x0
     c88: 00 00 00 00 20 c0 04 50      	v.mov.b32	vreg19, 0x0
     c90: 00 00 00 00 20 00 05 50      	v.mov.b32	vreg20, 0x0
     c98: 00 00 00 00 20 40 05 50      	v.mov.b32	vreg21, 0x0
     ca0: 00 00 00 00 20 80 09 50      	v.mov.b32	vreg38, 0x0
     ca8: 00 00 00 00 20 c0 09 50      	v.mov.b32	vreg39, 0x0
     cb0: 00 00 00 00 20 00 0a 50      	v.mov.b32	vreg40, 0x0
     cb8: 00 00 00 00 20 40 0a 50      	v.mov.b32	vreg41, 0x0
     cc0: 00 00 00 00 20 80 0a 50      	v.mov.b32	vreg42, 0x0
     cc8: 00 00 00 00 20 c0 0a 50      	v.mov.b32	vreg43, 0x0
     cd0: 00 00 00 00 20 00 0b 50      	v.mov.b32	vreg44, 0x0
     cd8: 00 00 00 00 20 40 0b 50      	v.mov.b32	vreg45, 0x0
     ce0: 00 00 00 00 20 80 11 50      	v.mov.b32	vreg70, 0x0
     ce8: 00 00 00 00 20 c0 11 50      	v.mov.b32	vreg71, 0x0
     cf0: 00 00 00 00 20 00 12 50      	v.mov.b32	vreg72, 0x0
     cf8: 00 00 00 00 20 40 12 50      	v.mov.b32	vreg73, 0x0
     d00: 00 00 00 00 20 80 12 50      	v.mov.b32	vreg74, 0x0
     d08: 00 00 00 00 20 c0 12 50      	v.mov.b32	vreg75, 0x0
     d10: 00 00 00 00 20 00 13 50      	v.mov.b32	vreg76, 0x0
     d18: 00 00 00 00 20 40 13 50      	v.mov.b32	vreg77, 0x0

0000000000000d20 <BB0_16>:
     d20: 00 00 00 00 00 00 f1 08      	s.wait	pipe_flush
     d28: 40 31 00 00 20 23 23 c9      	vmem.ld.b32x4	vreg[140:143], [0x0] @vreg[138:139]
     d30: 00 00 00 00 00 00 00 08      	s.nop
     d38: 00 70 00 00 a0 c1 00 26      	s.and.b32	sreg3, sreg6, 0x7000
     d40: 00 00 00 00 00 00 00 de      	vmem.fence.blk
     d48: 80 3f e2 43 c0 40 62 67      	v.lop3.b32	vreg137, sreg3, vreg135, vreg136 # 0xfe
     d50: 00 00 00 00 00 40 f1 08      	s.wait	vmem_fence_blk
     d58: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     d60: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     d68: 00 00 00 00 00 00 c4 08      	s.wait	vldcnt(0)
     d70: 08 80 00 00 60 22 23 ed      	tsm.st.b32x4	vreg[140:143], [0x0 + vreg137 * 0x2]
     d78: 00 00 00 00 00 00 00 08      	s.nop
     d80: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     d88: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     d90: 0c 00 00 10 20 80 00 09      	s.cbr.az	sreg2, 0xc <BB0_18>
     d98: 00 00 80 01 00 c2 40 20      	s.add.i32	sreg3, sreg8, sreg3
     da0: 01 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x1
     da8: 00 00 80 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg3
     db0: 00 00 01 00 e0 c0 40 20      	s.add.i32	sreg3, sreg3, 0x10000
     db8: 00 00 00 00 00 04 10 1a      	s.mov.b64	sreg[64:65], sreg[16:17]
     dc0: 00 00 00 00 80 83 0f 1a      	s.mov.b64	sreg[62:63], sreg[14:15]
     dc8: 00 00 00 00 80 84 10 1a      	s.mov.b64	sreg[66:67], sreg[18:19]
     dd0: 00 00 00 00 00 03 0f 1a      	s.mov.b64	sreg[60:61], sreg[12:13]
     dd8: 00 00 00 00 00 85 0f 18      	s.mov.b32	sreg62, sreg20
     de0: 00 00 00 00 00 04 10 18      	s.mov.b32	sreg64, sreg16
     de8: 00 00 00 00 c0 80 3c 18      	s.mov.b32	x0, sreg3
     df0: 81 07 02 18 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[60:67], sreg[24:31]

0000000000000df8 <BB0_18>:
     df8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     e00: 00 90 ff ff a0 c1 40 20      	s.add.i32	sreg3, sreg6, 0xffff9000
     e08: 00 70 00 00 e0 c0 00 26      	s.and.b32	sreg3, sreg3, 0x7000
     e10: 00 00 00 43 c0 40 62 9a      	v.or.b32	vreg137, sreg3, vreg134
     e18: 00 00 80 04 c0 c0 40 20      	s.add.i32	sreg3, sreg3, sreg9
     e20: 01 00 00 00 e0 c0 80 28      	s.shll.b32	sreg3, sreg3, 0x1
     e28: 00 00 80 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg3
     e30: 00 00 01 00 e0 40 45 20      	s.add.i32	sreg21, sreg3, 0x10000
     e38: 20 00 01 00 e0 80 45 20      	s.add.i32	sreg22, sreg3, 0x10020
     e40: 40 00 01 00 e0 c0 45 20      	s.add.i32	sreg23, sreg3, 0x10040
     e48: 60 00 01 00 e0 c0 40 20      	s.add.i32	sreg3, sreg3, 0x10060
     e50: 07 00 00 00 00 40 f0 08      	s.wait	commit_group(7)
     e58: 00 00 00 00 00 00 00 08      	s.nop
     e60: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     e68: 04 00 00 00 60 45 05 28      	s.shrl.b32	sreg21, sreg21, 0x4
     e70: 04 00 00 00 a0 85 05 28      	s.shrl.b32	sreg22, sreg22, 0x4
     e78: 04 00 00 00 e0 c5 05 28      	s.shrl.b32	sreg23, sreg23, 0x4
     e80: 04 00 00 00 e0 c0 00 28      	s.shrl.b32	sreg3, sreg3, 0x4
     e88: 00 10 00 00 a0 81 41 20      	s.add.i32	sreg6, sreg6, 0x1000
     e90: 10 00 00 00 20 05 45 20      	s.add.i32	sreg20, sreg20, 0x10
     e98: 08 80 00 00 60 22 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x0 + vreg137 * 0x2]
     ea0: 00 00 00 00 00 00 00 08      	s.nop
     ea8: 08 80 00 20 60 22 a4 fe      	tsm.ld.mat.b32x4	vreg[144:147], [0x200 + vreg137 * 0x2]
     eb0: 00 00 00 00 00 00 00 08      	s.nop
     eb8: 08 80 00 40 60 22 a5 fe      	tsm.ld.mat.b32x4	vreg[148:151], [0x400 + vreg137 * 0x2]
     ec0: 00 00 00 00 00 00 00 08      	s.nop
     ec8: 08 80 00 60 60 22 a6 fe      	tsm.ld.mat.b32x4	vreg[152:155], [0x600 + vreg137 * 0x2]
     ed0: e0 00 04 15 01 00 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[156:159], [sreg21] @sreg7
     ed8: e0 00 04 16 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg22] @sreg7
     ee0: e0 00 04 17 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg23] @sreg7
     ee8: e0 00 04 03 01 00 ea ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[168:171], [sreg3] @sreg7
     ef0: 20 00 00 00 20 40 22 50      	v.mov.b32	vreg137, 0x20
     ef8: 00 80 e2 44 40 be 62 65      	v.madw.i64.i32	vreg[138:139], c0x1, vreg137, vreg[138:139]
     f00: 00 c0 00 10 a0 41 c4 2f      	s.cmp.eq.i32	sreg3, sreg6, 0x100000
     f08: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
     f10: 00 84 55 ce 06 a3 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[140:143], vreg[156:159].reuse, vreg[86:93]
     f18: 00 84 59 ce 04 a4 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[144:147], vreg[156:159], vreg[102:109]
     f20: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
     f28: 00 84 5b d0 06 a3 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[140:143], vreg[160:163].reuse, vreg[110:117]
     f30: 00 84 57 d0 04 a4 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[144:147], vreg[160:163], vreg[94:101]
     f38: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
     f40: 00 84 5d d2 06 a3 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[140:143], vreg[164:167].reuse, vreg[118:125]
     f48: 00 84 53 d2 04 a4 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[144:147], vreg[164:167], vreg[78:85]
     f50: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     f58: 00 84 5f d4 06 a3 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[140:143], vreg[168:171].reuse, vreg[126:133]
     f60: 00 84 4f d4 04 a4 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[144:147], vreg[168:171], vreg[62:69]
     f68: 00 84 4d ce 05 a5 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[148:151].reuse, vreg[156:159], vreg[54:61]
     f70: 00 84 4b d0 05 a5 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[148:151].reuse, vreg[160:163], vreg[46:53]
     f78: 00 84 47 d2 05 a5 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[148:151].reuse, vreg[164:167], vreg[30:37]
     f80: 00 84 45 d4 04 a5 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[148:151], vreg[168:171], vreg[22:29]
     f88: 00 84 41 ce 05 a6 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[152:155].reuse, vreg[156:159], vreg[6:13]
     f90: 00 84 43 d0 05 a6 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[152:155].reuse, vreg[160:163], vreg[14:21]
     f98: 00 84 49 d2 05 a6 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[152:155].reuse, vreg[164:167], vreg[38:45]
     fa0: 00 84 51 d4 04 a6 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[152:155], vreg[168:171], vreg[70:77]
     fa8: ae ff 0f 10 20 c0 00 09      	s.cbr.az	sreg3, 0xfffae <BB0_16>
     fb0: 00 10 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x1000
     fb8: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
     fc0: 00 00 01 00 20 c0 00 18      	s.mov.b32	sreg3, 0x10000
     fc8: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
     fd0: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
     fd8: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
     fe0: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
     fe8: 06 00 00 00 00 40 f0 08      	s.wait	commit_group(6)
     ff0: 00 00 00 00 00 00 00 08      	s.nop
     ff8: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1000: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    1008: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    1010: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    1018: 01 00 10 00 20 c0 01 18      	s.mov.b32	sreg7, 0x100001
    1020: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    1028: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    1030: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    1038: 0a 00 00 00 60 c1 a1 a2      	v.shll.b32	vreg135, vreg5, 0xa
    1040: 00 02 40 80 80 22 c0 6f      	v.reg.dchk	vreg0, !vreg138, vreg0, vreg0
    1048: 08 80 00 84 a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x840 + vreg134 * 0x2]
    1050: 00 70 00 00 e0 e1 21 9a      	v.and.b32	vreg135, vreg135, 0x7000
    1058: 00 00 00 00 00 00 00 08      	s.nop
    1060: 08 80 40 84 a0 21 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x844 + vreg134 * 0x2]
    1068: 00 00 00 00 00 00 00 08      	s.nop
    1070: 08 80 80 84 a0 21 a4 fe      	tsm.ld.mat.b32x4	vreg[144:147], [0x848 + vreg134 * 0x2]
    1078: 00 00 00 00 00 00 00 08      	s.nop
    1080: 08 80 c0 84 a0 21 a5 fe      	tsm.ld.mat.b32x4	vreg[148:151], [0x84c + vreg134 * 0x2]
    1088: e0 00 04 06 01 00 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[152:155], [sreg6] @sreg7
    1090: e0 00 04 08 01 00 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[156:159], [sreg8] @sreg7
    1098: e0 00 04 09 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg9] @sreg7
    10a0: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    10a8: 05 00 00 00 00 40 f0 08      	s.wait	commit_group(5)
    10b0: 00 00 00 00 00 00 00 08      	s.nop
    10b8: 00 20 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x2000
    10c0: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    10c8: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    10d0: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    10d8: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
    10e0: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
    10e8: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    10f0: 00 84 55 cc 05 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139].reuse, vreg[152:155], vreg[86:93]
    10f8: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    1100: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    1108: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    1110: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1118: 00 84 5b ce 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[156:159], vreg[110:117]
    1120: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    1128: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    1130: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1138: 00 84 5d d0 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[160:163], vreg[118:125]
    1140: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1148: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    1150: 00 84 5f d2 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[164:167], vreg[126:133]
    1158: 00 84 59 cc 05 a3 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[140:143].reuse, vreg[152:155], vreg[102:109]
    1160: 08 80 00 88 a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x880 + vreg134 * 0x2]
    1168: 00 84 57 ce 05 a3 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[140:143].reuse, vreg[156:159], vreg[94:101]
    1170: 00 00 00 00 00 00 00 08      	s.nop
    1178: 00 84 53 d0 05 a3 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[140:143].reuse, vreg[160:163], vreg[78:85]
    1180: 00 84 4f d2 04 a3 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[140:143], vreg[164:167], vreg[62:69]
    1188: 00 84 4d cc 06 a4 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[144:147], vreg[152:155].reuse, vreg[54:61]
    1190: 00 84 41 cc 04 a5 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[148:151], vreg[152:155], vreg[6:13]
    1198: 00 84 4b ce 05 a4 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[144:147].reuse, vreg[156:159], vreg[46:53]
    11a0: 08 80 40 88 a0 21 a6 fe      	tsm.ld.mat.b32x4	vreg[152:155], [0x884 + vreg134 * 0x2]
    11a8: 00 84 47 d0 05 a4 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[144:147].reuse, vreg[160:163], vreg[30:37]
    11b0: 00 00 00 00 00 00 00 08      	s.nop
    11b8: 08 80 80 88 a0 21 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x888 + vreg134 * 0x2]
    11c0: 00 84 45 d2 04 a4 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[144:147], vreg[164:167], vreg[22:29]
    11c8: 00 00 00 00 00 00 00 08      	s.nop
    11d0: 00 84 43 ce 05 a5 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[148:151].reuse, vreg[156:159], vreg[14:21]
    11d8: 00 84 49 d0 05 a5 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[148:151].reuse, vreg[160:163], vreg[38:45]
    11e0: 08 80 c0 88 a0 21 a7 fe      	tsm.ld.mat.b32x4	vreg[156:159], [0x88c + vreg134 * 0x2]
    11e8: 00 84 51 d2 04 a5 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[148:151], vreg[164:167], vreg[70:77]
    11f0: e0 00 04 06 01 00 e4 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[144:147], [sreg6] @sreg7
    11f8: e0 00 04 08 01 00 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[148:151], [sreg8] @sreg7
    1200: e0 00 04 09 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg9] @sreg7
    1208: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    1210: 04 00 00 00 00 40 f0 08      	s.wait	commit_group(4)
    1218: 00 00 00 00 00 00 00 08      	s.nop
    1220: 00 30 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x3000
    1228: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1230: 00 84 55 c8 06 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139], vreg[144:147].reuse, vreg[86:93]
    1238: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    1240: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    1248: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    1250: 00 84 59 c8 04 a6 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[152:155], vreg[144:147], vreg[102:109]
    1258: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
    1260: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
    1268: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    1270: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1278: 00 84 5b ca 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[148:151], vreg[110:117]
    1280: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    1288: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    1290: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    1298: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    12a0: 00 84 5d d0 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[160:163], vreg[118:125]
    12a8: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    12b0: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    12b8: 00 84 5f d2 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[164:167], vreg[126:133]
    12c0: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    12c8: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    12d0: 00 84 57 ca 05 a6 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[152:155].reuse, vreg[148:151], vreg[94:101]
    12d8: 00 84 53 d0 05 a6 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[152:155].reuse, vreg[160:163], vreg[78:85]
    12e0: 08 80 00 8c a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x8c0 + vreg134 * 0x2]
    12e8: 00 84 4f d2 04 a6 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[152:155], vreg[164:167], vreg[62:69]
    12f0: 00 00 00 00 00 00 00 08      	s.nop
    12f8: 00 84 4d c8 06 a3 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[140:143], vreg[144:147].reuse, vreg[54:61]
    1300: 00 84 41 c8 04 a7 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[156:159], vreg[144:147], vreg[6:13]
    1308: 00 84 4b ca 05 a3 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[140:143].reuse, vreg[148:151], vreg[46:53]
    1310: 08 80 40 8c a0 21 a4 fe      	tsm.ld.mat.b32x4	vreg[144:147], [0x8c4 + vreg134 * 0x2]
    1318: 00 84 47 d0 04 a3 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[140:143], vreg[160:163], vreg[30:37]
    1320: 00 00 00 00 00 00 00 08      	s.nop
    1328: 00 84 43 ca 04 a7 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[156:159], vreg[148:151], vreg[14:21]
    1330: 00 84 45 d2 04 a3 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[140:143], vreg[164:167], vreg[22:29]
    1338: 08 80 80 8c a0 21 a5 fe      	tsm.ld.mat.b32x4	vreg[148:151], [0x8c8 + vreg134 * 0x2]
    1340: 00 84 49 d0 05 a7 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[156:159].reuse, vreg[160:163], vreg[38:45]
    1348: 00 00 00 00 00 00 00 08      	s.nop
    1350: 08 80 c0 8c a0 21 a6 fe      	tsm.ld.mat.b32x4	vreg[152:155], [0x8cc + vreg134 * 0x2]
    1358: e0 00 04 06 01 00 e3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[140:143], [sreg6] @sreg7
    1360: 00 84 51 d2 04 a7 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[156:159], vreg[164:167], vreg[70:77]
    1368: e0 00 04 08 01 00 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[156:159], [sreg8] @sreg7
    1370: e0 00 04 09 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg9] @sreg7
    1378: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    1380: 03 00 00 00 00 40 f0 08      	s.wait	commit_group(3)
    1388: 00 00 00 00 00 00 00 08      	s.nop
    1390: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1398: 00 84 55 c6 06 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139], vreg[140:143].reuse, vreg[86:93]
    13a0: 00 40 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x4000
    13a8: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    13b0: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    13b8: 00 84 59 c6 06 a4 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[144:147], vreg[140:143].reuse, vreg[102:109]
    13c0: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    13c8: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
    13d0: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
    13d8: 00 84 4d c6 04 a5 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[148:151], vreg[140:143], vreg[54:61]
    13e0: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    13e8: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    13f0: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    13f8: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1400: 00 84 5b ce 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[156:159], vreg[110:117]
    1408: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    1410: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    1418: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1420: 00 84 5d d0 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[160:163], vreg[118:125]
    1428: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1430: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    1438: 00 84 5f d2 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[164:167], vreg[126:133]
    1440: 00 84 57 ce 05 a4 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[144:147].reuse, vreg[156:159], vreg[94:101]
    1448: 08 80 00 90 a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x900 + vreg134 * 0x2]
    1450: 00 84 53 d0 04 a4 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[144:147], vreg[160:163], vreg[78:85]
    1458: 00 00 00 00 00 00 00 08      	s.nop
    1460: 00 84 41 c6 04 a6 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[152:155], vreg[140:143], vreg[6:13]
    1468: 00 84 4f d2 04 a4 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[144:147], vreg[164:167], vreg[62:69]
    1470: 08 80 40 90 a0 21 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x904 + vreg134 * 0x2]
    1478: 00 84 4b ce 05 a5 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[148:151].reuse, vreg[156:159], vreg[46:53]
    1480: 00 00 00 00 00 00 00 08      	s.nop
    1488: 08 80 80 90 a0 21 a4 fe      	tsm.ld.mat.b32x4	vreg[144:147], [0x908 + vreg134 * 0x2]
    1490: 00 84 47 d0 04 a5 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[148:151], vreg[160:163], vreg[30:37]
    1498: 00 00 00 00 00 00 00 08      	s.nop
    14a0: 00 84 43 ce 04 a6 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[152:155], vreg[156:159], vreg[14:21]
    14a8: 00 84 45 d2 04 a5 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[148:151], vreg[164:167], vreg[22:29]
    14b0: 08 80 c0 90 a0 21 a7 fe      	tsm.ld.mat.b32x4	vreg[156:159], [0x90c + vreg134 * 0x2]
    14b8: 00 84 49 d0 05 a6 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[152:155].reuse, vreg[160:163], vreg[38:45]
    14c0: e0 00 04 06 01 00 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[148:151], [sreg6] @sreg7
    14c8: 00 84 51 d2 04 a6 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[152:155], vreg[164:167], vreg[70:77]
    14d0: e0 00 04 08 01 00 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[152:155], [sreg8] @sreg7
    14d8: e0 00 04 09 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg9] @sreg7
    14e0: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    14e8: 02 00 00 00 00 40 f0 08      	s.wait	commit_group(2)
    14f0: 00 00 00 00 00 00 00 08      	s.nop
    14f8: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1500: 00 84 55 ca 06 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139], vreg[148:151].reuse, vreg[86:93]
    1508: 00 50 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x5000
    1510: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    1518: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    1520: 00 84 59 ca 06 a3 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[140:143], vreg[148:151].reuse, vreg[102:109]
    1528: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    1530: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
    1538: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
    1540: 00 84 4d ca 04 a4 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[144:147], vreg[148:151], vreg[54:61]
    1548: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    1550: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    1558: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    1560: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1568: 00 84 5b cc 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[152:155], vreg[110:117]
    1570: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    1578: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    1580: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1588: 00 84 5d d0 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[160:163], vreg[118:125]
    1590: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1598: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    15a0: 00 84 5f d2 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[164:167], vreg[126:133]
    15a8: 00 84 57 cc 05 a3 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[140:143].reuse, vreg[152:155], vreg[94:101]
    15b0: 08 80 00 94 a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x940 + vreg134 * 0x2]
    15b8: 00 84 53 d0 04 a3 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[140:143], vreg[160:163], vreg[78:85]
    15c0: 00 00 00 00 00 00 00 08      	s.nop
    15c8: 00 84 41 ca 04 a7 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[156:159], vreg[148:151], vreg[6:13]
    15d0: 00 84 4f d2 04 a3 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[140:143], vreg[164:167], vreg[62:69]
    15d8: 08 80 40 94 a0 21 a5 fe      	tsm.ld.mat.b32x4	vreg[148:151], [0x944 + vreg134 * 0x2]
    15e0: 00 84 4b cc 05 a4 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[144:147].reuse, vreg[152:155], vreg[46:53]
    15e8: 00 00 00 00 00 00 00 08      	s.nop
    15f0: 08 80 80 94 a0 21 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x948 + vreg134 * 0x2]
    15f8: 00 84 47 d0 04 a4 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[144:147], vreg[160:163], vreg[30:37]
    1600: 00 00 00 00 00 00 00 08      	s.nop
    1608: 00 84 43 cc 04 a7 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[156:159], vreg[152:155], vreg[14:21]
    1610: 00 84 45 d2 04 a4 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[144:147], vreg[164:167], vreg[22:29]
    1618: 08 80 c0 94 a0 21 a6 fe      	tsm.ld.mat.b32x4	vreg[152:155], [0x94c + vreg134 * 0x2]
    1620: 00 84 49 d0 05 a7 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[156:159].reuse, vreg[160:163], vreg[38:45]
    1628: e0 00 04 06 01 00 e4 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[144:147], [sreg6] @sreg7
    1630: 00 84 51 d2 04 a7 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[156:159], vreg[164:167], vreg[70:77]
    1638: e0 00 04 08 01 00 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[156:159], [sreg8] @sreg7
    1640: e0 00 04 09 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg9] @sreg7
    1648: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    1650: 01 00 00 00 00 40 f0 08      	s.wait	commit_group(1)
    1658: 00 00 00 00 00 00 00 08      	s.nop
    1660: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1668: 00 84 55 c8 06 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139], vreg[144:147].reuse, vreg[86:93]
    1670: 00 60 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x6000
    1678: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    1680: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    1688: 00 84 59 c8 06 a5 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[148:151], vreg[144:147].reuse, vreg[102:109]
    1690: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    1698: 20 00 00 00 a0 00 42 20      	s.add.i32	sreg8, sreg2, 0x20
    16a0: 40 00 00 00 a0 40 42 20      	s.add.i32	sreg9, sreg2, 0x40
    16a8: 00 84 4d c8 04 a3 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[140:143], vreg[144:147], vreg[54:61]
    16b0: 04 00 00 00 a0 80 01 28      	s.shrl.b32	sreg6, sreg2, 0x4
    16b8: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    16c0: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    16c8: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    16d0: 00 84 5b ce 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[156:159], vreg[110:117]
    16d8: 04 00 00 00 60 42 02 28      	s.shrl.b32	sreg9, sreg9, 0x4
    16e0: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    16e8: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    16f0: 00 84 5d d0 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[160:163], vreg[118:125]
    16f8: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1700: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    1708: 00 84 5f d2 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[164:167], vreg[126:133]
    1710: 00 84 57 ce 05 a5 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[148:151].reuse, vreg[156:159], vreg[94:101]
    1718: 08 80 00 98 a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x980 + vreg134 * 0x2]
    1720: 00 84 53 d0 05 a5 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[148:151].reuse, vreg[160:163], vreg[78:85]
    1728: 00 00 00 00 00 00 00 08      	s.nop
    1730: 00 84 4f d2 04 a5 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[148:151], vreg[164:167], vreg[62:69]
    1738: 00 84 4b ce 06 a3 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[140:143], vreg[156:159].reuse, vreg[46:53]
    1740: 00 84 43 ce 04 a6 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[152:155], vreg[156:159], vreg[14:21]
    1748: 00 84 47 d0 05 a3 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[140:143].reuse, vreg[160:163], vreg[30:37]
    1750: 08 80 40 98 a0 21 a7 fe      	tsm.ld.mat.b32x4	vreg[156:159], [0x984 + vreg134 * 0x2]
    1758: 00 84 45 d2 04 a3 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[140:143], vreg[164:167], vreg[22:29]
    1760: 00 00 00 00 00 00 00 08      	s.nop
    1768: 00 84 49 d0 05 a6 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[152:155].reuse, vreg[160:163], vreg[38:45]
    1770: 00 84 41 c8 05 a6 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[152:155].reuse, vreg[144:147], vreg[6:13]
    1778: 08 80 80 98 a0 21 a8 fe      	tsm.ld.mat.b32x4	vreg[160:163], [0x988 + vreg134 * 0x2]
    1780: 00 84 51 d2 04 a6 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[152:155], vreg[164:167], vreg[70:77]
    1788: 00 00 00 00 00 00 00 08      	s.nop
    1790: 08 80 c0 98 a0 21 a9 fe      	tsm.ld.mat.b32x4	vreg[164:167], [0x98c + vreg134 * 0x2]
    1798: e0 00 04 06 01 00 e3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[140:143], [sreg6] @sreg7
    17a0: e0 00 04 08 01 00 e4 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[144:147], [sreg8] @sreg7
    17a8: e0 00 04 09 01 00 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[152:155], [sreg9] @sreg7
    17b0: e0 00 04 02 01 00 ea ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[168:171], [sreg2] @sreg7
    17b8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
    17c0: 00 00 00 00 00 40 f0 08      	s.wait	commit_group(0)
    17c8: 00 00 00 00 00 00 00 08      	s.nop
    17d0: 00 70 00 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x7000
    17d8: 00 fc ff 7f a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x7ffffc00
    17e0: 01 00 00 00 a0 80 80 28      	s.shll.b32	sreg2, sreg2, 0x1
    17e8: 00 00 00 01 c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg2
    17f0: 20 00 00 00 a0 40 41 20      	s.add.i32	sreg5, sreg2, 0x20
    17f8: 40 00 00 00 a0 80 41 20      	s.add.i32	sreg6, sreg2, 0x40
    1800: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1808: 00 84 55 c6 05 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[136:139].reuse, vreg[140:143], vreg[86:93]
    1810: 04 00 00 00 a0 c0 00 28      	s.shrl.b32	sreg3, sreg2, 0x4
    1818: 60 00 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x60
    1820: 04 00 00 00 60 41 01 28      	s.shrl.b32	sreg5, sreg5, 0x4
    1828: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1830: 00 84 5b c8 05 a2 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[136:139].reuse, vreg[144:147], vreg[110:117]
    1838: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
    1840: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
    1848: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1850: 00 84 5d cc 05 a2 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[136:139].reuse, vreg[152:155], vreg[118:125]
    1858: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1860: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
    1868: 00 84 5f d4 04 a2 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[136:139], vreg[168:171], vreg[126:133]
    1870: 00 84 59 c6 05 a7 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[156:159].reuse, vreg[140:143], vreg[102:109]
    1878: 08 80 00 9c a0 21 a5 fe      	tsm.ld.mat.b32x4	vreg[148:151], [0x9c0 + vreg134 * 0x2]
    1880: 00 84 57 c8 05 a7 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[156:159].reuse, vreg[144:147], vreg[94:101]
    1888: 00 00 00 00 00 00 00 08      	s.nop
    1890: 00 84 53 cc 05 a7 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[156:159].reuse, vreg[152:155], vreg[78:85]
    1898: 00 84 4f d4 04 a7 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[156:159], vreg[168:171], vreg[62:69]
    18a0: 00 84 4d c6 05 a8 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[160:163].reuse, vreg[140:143], vreg[54:61]
    18a8: 00 84 4b c8 06 a8 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[160:163], vreg[144:147].reuse, vreg[46:53]
    18b0: 00 84 43 c8 05 a9 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[164:167].reuse, vreg[144:147], vreg[14:21]
    18b8: 00 84 41 c6 04 a9 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[164:167], vreg[140:143], vreg[6:13]
    18c0: 08 80 40 9c a0 21 a4 fe      	tsm.ld.mat.b32x4	vreg[144:147], [0x9c4 + vreg134 * 0x2]
    18c8: 00 84 47 cc 05 a8 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[160:163].reuse, vreg[152:155], vreg[30:37]
    18d0: 00 00 00 00 00 00 00 08      	s.nop
    18d8: 08 80 80 9c a0 21 a3 fe      	tsm.ld.mat.b32x4	vreg[140:143], [0x9c8 + vreg134 * 0x2]
    18e0: 00 84 45 d4 04 a8 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[160:163], vreg[168:171], vreg[22:29]
    18e8: 00 00 00 00 00 00 00 08      	s.nop
    18f0: 08 80 c0 9c a0 21 a2 fe      	tsm.ld.mat.b32x4	vreg[136:139], [0x9cc + vreg134 * 0x2]
    18f8: e0 00 04 03 01 00 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[156:159], [sreg3] @sreg7
    1900: 00 84 49 cc 05 a9 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[164:167].reuse, vreg[152:155], vreg[38:45]
    1908: 00 84 51 d4 04 a9 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[164:167], vreg[168:171], vreg[70:77]
    1910: 0d 00 00 00 61 81 a1 a2      	v.shll.b32	vreg134, vreg5.reuse, 0xd
    1918: 01 00 00 00 60 41 81 a2      	v.shll.b32	vreg5, vreg5, 0x1
    1920: 00 00 0c 00 20 c0 00 18      	s.mov.b32	sreg3, 0xc0000
    1928: e0 00 04 05 01 00 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[152:155], [sreg5] @sreg7
    1930: 80 fa 61 43 c0 80 61 67      	v.lop3.b32	vreg134, sreg3, vreg134, vreg135 # 0xea
    1938: e0 00 04 06 01 00 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[160:163], [sreg6] @sreg7
    1940: e0 00 04 02 01 00 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[164:167], [sreg2] @sreg7
    1948: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    1950: 00 84 55 ce 06 a5 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[148:151], vreg[156:159].reuse, vreg[86:93]
    1958: 08 00 00 00 a0 89 80 28      	s.shll.b32	sreg2, sreg38, 0x8
    1960: 00 80 00 43 40 be 61 64      	v.madl.i32	vreg134, c0x1, vreg134, sreg2
    1968: c0 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0xc0
    1970: 00 84 59 ce 06 a4 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[144:147], vreg[156:159].reuse, vreg[102:109]
    1978: 80 ba 61 02 80 00 41 67      	v.lop3.b32	vreg4, sreg2, vreg4, vreg134 # 0xea
    1980: 06 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0x6
    1988: 80 3a c1 02 80 00 41 67      	v.lop3.b32	vreg4, sreg2, vreg5, vreg4 # 0xea
    1990: 00 84 4d ce 04 a3 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[140:143], vreg[156:159], vreg[54:61]
    1998: 00 00 01 02 40 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg4, sreg4
    19a0: 00 80 00 00 20 80 0e 18      	s.mov.b32	sreg58, 0x8000
    19a8: 00 80 0e 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg58
    19b0: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    19b8: 00 84 5b cc 05 a5 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[148:151].reuse, vreg[152:155], vreg[110:117]
    19c0: 08 80 00 00 20 c0 0e 18      	s.mov.b32	sreg59, 0x8008
    19c8: 00 c0 0e 02 42 be 61 64      	v.madl.i32	vreg134, c0x1, vreg4.reuse, sreg59
    19d0: 48 01 01 00 24 81 d5 cc      	vmem.st.b32x2.sign	vreg[86:87], [0x0 + vreg4 * 0x4] @sreg[10:11]
    19d8: 10 80 00 00 20 00 0f 18      	s.mov.b32	sreg60, 0x8010
    19e0: 00 00 0f 02 42 fe 61 64      	v.madl.i32	vreg135, c0x1, vreg4.reuse, sreg60
    19e8: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    19f0: 00 84 5d d0 05 a5 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[148:151].reuse, vreg[160:163], vreg[118:125]
    19f8: 48 01 01 00 64 01 d6 cc      	vmem.st.b32x2.sign	vreg[88:89], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1a00: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1a08: 00 84 5f d2 04 a5 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[148:151], vreg[164:167], vreg[126:133]
    1a10: 48 01 01 02 24 81 d6 cc      	vmem.st.b32x2.sign	vreg[90:91], [0x20 + vreg4 * 0x4] @sreg[10:11]
    1a18: 00 84 57 cc 05 a4 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[144:147].reuse, vreg[152:155], vreg[94:101]
    1a20: 48 01 01 00 a4 21 d7 cc      	vmem.st.b32x2.sign	vreg[92:93], [0x0 + vreg134 * 0x4] @sreg[10:11]
    1a28: 00 84 53 d0 05 a4 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[144:147].reuse, vreg[160:163], vreg[78:85]
    1a30: 48 01 01 04 24 81 db cc      	vmem.st.b32x2.sign	vreg[110:111], [0x40 + vreg4 * 0x4] @sreg[10:11]
    1a38: 28 80 00 00 20 40 0f 18      	s.mov.b32	sreg61, 0x8028
    1a40: 00 40 0f 02 42 be 55 64      	v.madl.i32	vreg86, c0x1, vreg4.reuse, sreg61
    1a48: 38 80 00 00 20 80 0f 18      	s.mov.b32	sreg62, 0x8038
    1a50: 00 80 0f 02 42 fe 55 64      	v.madl.i32	vreg87, c0x1, vreg4.reuse, sreg62
    1a58: 00 84 4f d2 04 a4 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[144:147], vreg[164:167], vreg[62:69]
    1a60: 48 01 01 00 e4 21 dc cc      	vmem.st.b32x2.sign	vreg[112:113], [0x0 + vreg135 * 0x4] @sreg[10:11]
    1a68: 30 80 00 00 20 c0 0f 18      	s.mov.b32	sreg63, 0x8030
    1a70: 00 c0 0f 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg63
    1a78: 00 00 01 00 20 00 12 18      	s.mov.b32	sreg72, 0x10000
    1a80: 00 00 12 02 42 3e 56 64      	v.madl.i32	vreg88, c0x1, vreg4.reuse, sreg72
    1a88: 00 84 4b cc 05 a3 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[140:143].reuse, vreg[152:155], vreg[46:53]
    1a90: 48 01 01 06 24 81 dc cc      	vmem.st.b32x2.sign	vreg[114:115], [0x60 + vreg4 * 0x4] @sreg[10:11]
    1a98: 00 80 01 00 20 40 12 18      	s.mov.b32	sreg73, 0x18000
    1aa0: 00 40 12 02 42 7e 56 64      	v.madl.i32	vreg89, c0x1, vreg4.reuse, sreg73
    1aa8: 08 00 01 00 20 80 12 18      	s.mov.b32	sreg74, 0x10008
    1ab0: 00 80 12 02 42 be 56 64      	v.madl.i32	vreg90, c0x1, vreg4.reuse, sreg74
    1ab8: 00 84 47 d0 04 a3 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[30:37], vreg[140:143], vreg[160:163], vreg[30:37]
    1ac0: 08 80 01 00 20 c0 12 18      	s.mov.b32	sreg75, 0x18008
    1ac8: 00 c0 12 02 42 fe 56 64      	v.madl.i32	vreg91, c0x1, vreg4.reuse, sreg75
    1ad0: 10 00 01 00 20 00 13 18      	s.mov.b32	sreg76, 0x10010
    1ad8: 00 00 13 02 42 3e 57 64      	v.madl.i32	vreg92, c0x1, vreg4.reuse, sreg76
    1ae0: 18 80 01 00 20 40 13 18      	s.mov.b32	sreg77, 0x18018
    1ae8: 00 40 13 02 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg4.reuse, sreg77
    1af0: 00 84 41 ce 05 a2 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[6:13], vreg[136:139].reuse, vreg[156:159], vreg[6:13]
    1af8: 00 84 43 cc 05 a2 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[14:21], vreg[136:139].reuse, vreg[152:155], vreg[14:21]
    1b00: 00 84 49 d0 05 a2 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[38:45], vreg[136:139].reuse, vreg[160:163], vreg[38:45]
    1b08: 00 84 51 d2 06 a2 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[136:139], vreg[164:167].reuse, vreg[70:77]
    1b10: 00 84 45 d2 04 a3 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[22:29], vreg[140:143], vreg[164:167], vreg[22:29]
    1b18: 18 80 00 00 20 80 13 18      	s.mov.b32	sreg78, 0x8018
    1b20: 00 80 13 02 42 3e 62 64      	v.madl.i32	vreg136, c0x1, vreg4.reuse, sreg78
    1b28: 20 80 00 00 20 c0 13 18      	s.mov.b32	sreg79, 0x8020
    1b30: 00 c0 13 02 42 7e 62 64      	v.madl.i32	vreg137, c0x1, vreg4.reuse, sreg79
    1b38: 48 01 01 00 24 22 dd cc      	vmem.st.b32x2.sign	vreg[116:117], [0x0 + vreg136 * 0x4] @sreg[10:11]
    1b40: 48 01 01 08 24 81 dd cc      	vmem.st.b32x2.sign	vreg[118:119], [0x80 + vreg4 * 0x4] @sreg[10:11]
    1b48: 48 01 01 00 64 22 de cc      	vmem.st.b32x2.sign	vreg[120:121], [0x0 + vreg137 * 0x4] @sreg[10:11]
    1b50: 48 01 01 0a 24 81 de cc      	vmem.st.b32x2.sign	vreg[122:123], [0xa0 + vreg4 * 0x4] @sreg[10:11]
    1b58: 48 01 01 00 a4 15 df cc      	vmem.st.b32x2.sign	vreg[124:125], [0x0 + vreg86 * 0x4] @sreg[10:11]
    1b60: 48 01 01 0c 24 81 df cc      	vmem.st.b32x2.sign	vreg[126:127], [0xc0 + vreg4 * 0x4] @sreg[10:11]
    1b68: 48 01 01 00 64 01 e0 cc      	vmem.st.b32x2.sign	vreg[128:129], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1b70: 48 01 01 0e 24 81 e0 cc      	vmem.st.b32x2.sign	vreg[130:131], [0xe0 + vreg4 * 0x4] @sreg[10:11]
    1b78: 48 01 01 00 e4 15 e1 cc      	vmem.st.b32x2.sign	vreg[132:133], [0x0 + vreg87 * 0x4] @sreg[10:11]
    1b80: 48 01 01 00 24 96 d9 cc      	vmem.st.b32x2.sign	vreg[102:103], [0x0 + vreg88 * 0x4] @sreg[10:11]
    1b88: 10 80 01 00 20 00 16 18      	s.mov.b32	sreg88, 0x18010
    1b90: 00 00 16 02 42 be 55 64      	v.madl.i32	vreg86, c0x1, vreg4.reuse, sreg88
    1b98: 48 01 01 00 64 16 da cc      	vmem.st.b32x2.sign	vreg[104:105], [0x0 + vreg89 * 0x4] @sreg[10:11]
    1ba0: 48 01 01 00 a4 96 da cc      	vmem.st.b32x2.sign	vreg[106:107], [0x0 + vreg90 * 0x4] @sreg[10:11]
    1ba8: 18 00 01 00 20 40 16 18      	s.mov.b32	sreg89, 0x10018
    1bb0: 00 40 16 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg89
    1bb8: 48 01 01 00 e4 16 db cc      	vmem.st.b32x2.sign	vreg[108:109], [0x0 + vreg91 * 0x4] @sreg[10:11]
    1bc0: 48 01 01 00 24 97 d7 cc      	vmem.st.b32x2.sign	vreg[94:95], [0x0 + vreg92 * 0x4] @sreg[10:11]
    1bc8: 20 00 01 00 20 80 16 18      	s.mov.b32	sreg90, 0x10020
    1bd0: 00 80 16 02 42 fe 55 64      	v.madl.i32	vreg87, c0x1, vreg4.reuse, sreg90
    1bd8: 48 01 01 00 a4 15 d8 cc      	vmem.st.b32x2.sign	vreg[96:97], [0x0 + vreg86 * 0x4] @sreg[10:11]
    1be0: 20 80 01 00 20 c0 16 18      	s.mov.b32	sreg91, 0x18020
    1be8: 00 c0 16 02 42 3e 56 64      	v.madl.i32	vreg88, c0x1, vreg4.reuse, sreg91
    1bf0: 48 01 01 00 64 81 d8 cc      	vmem.st.b32x2.sign	vreg[98:99], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1bf8: 28 00 01 00 20 00 17 18      	s.mov.b32	sreg92, 0x10028
    1c00: 00 00 17 02 42 7e 56 64      	v.madl.i32	vreg89, c0x1, vreg4.reuse, sreg92
    1c08: 48 01 01 00 64 17 d9 cc      	vmem.st.b32x2.sign	vreg[100:101], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1c10: 28 80 01 00 20 40 17 18      	s.mov.b32	sreg93, 0x18028
    1c18: 00 40 17 02 42 be 56 64      	v.madl.i32	vreg90, c0x1, vreg4.reuse, sreg93
    1c20: 48 01 01 00 e4 95 d3 cc      	vmem.st.b32x2.sign	vreg[78:79], [0x0 + vreg87 * 0x4] @sreg[10:11]
    1c28: 30 00 01 00 20 80 17 18      	s.mov.b32	sreg94, 0x10030
    1c30: 00 80 17 02 42 fe 56 64      	v.madl.i32	vreg91, c0x1, vreg4.reuse, sreg94
    1c38: 48 01 01 00 24 16 d4 cc      	vmem.st.b32x2.sign	vreg[80:81], [0x0 + vreg88 * 0x4] @sreg[10:11]
    1c40: 30 80 01 00 20 c0 17 18      	s.mov.b32	sreg95, 0x18030
    1c48: 00 c0 17 02 42 3e 57 64      	v.madl.i32	vreg92, c0x1, vreg4.reuse, sreg95
    1c50: 48 01 01 00 64 96 d4 cc      	vmem.st.b32x2.sign	vreg[82:83], [0x0 + vreg89 * 0x4] @sreg[10:11]
    1c58: 38 00 01 00 20 00 1a 18      	s.mov.b32	sreg104, 0x10038
    1c60: 00 00 1a 02 42 be 55 64      	v.madl.i32	vreg86, c0x1, vreg4.reuse, sreg104
    1c68: 48 01 01 00 a4 16 d5 cc      	vmem.st.b32x2.sign	vreg[84:85], [0x0 + vreg90 * 0x4] @sreg[10:11]
    1c70: 38 80 01 00 20 40 1a 18      	s.mov.b32	sreg105, 0x18038
    1c78: 00 40 1a 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg105
    1c80: 48 01 01 00 e4 96 cf cc      	vmem.st.b32x2.sign	vreg[62:63], [0x0 + vreg91 * 0x4] @sreg[10:11]
    1c88: 00 00 02 00 20 80 1a 18      	s.mov.b32	sreg106, 0x20000
    1c90: 00 80 1a 02 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg4.reuse, sreg106
    1c98: 48 01 01 00 24 17 d0 cc      	vmem.st.b32x2.sign	vreg[64:65], [0x0 + vreg92 * 0x4] @sreg[10:11]
    1ca0: 00 80 02 00 20 c0 1a 18      	s.mov.b32	sreg107, 0x28000
    1ca8: 00 c0 1a 02 42 be 53 64      	v.madl.i32	vreg78, c0x1, vreg4.reuse, sreg107
    1cb0: 08 00 02 00 20 00 1b 18      	s.mov.b32	sreg108, 0x20008
    1cb8: 00 00 1b 02 42 fe 53 64      	v.madl.i32	vreg79, c0x1, vreg4.reuse, sreg108
    1cc0: 48 01 01 00 a4 95 d0 cc      	vmem.st.b32x2.sign	vreg[66:67], [0x0 + vreg86 * 0x4] @sreg[10:11]
    1cc8: 08 80 02 00 20 40 1b 18      	s.mov.b32	sreg109, 0x28008
    1cd0: 00 40 1b 02 42 3e 54 64      	v.madl.i32	vreg80, c0x1, vreg4.reuse, sreg109
    1cd8: 10 00 02 00 20 80 1b 18      	s.mov.b32	sreg110, 0x20010
    1ce0: 00 80 1b 02 42 7e 54 64      	v.madl.i32	vreg81, c0x1, vreg4.reuse, sreg110
    1ce8: 48 01 01 00 64 01 d1 cc      	vmem.st.b32x2.sign	vreg[68:69], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1cf0: 48 01 01 00 64 97 cd cc      	vmem.st.b32x2.sign	vreg[54:55], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1cf8: 48 01 01 00 a4 13 ce cc      	vmem.st.b32x2.sign	vreg[56:57], [0x0 + vreg78 * 0x4] @sreg[10:11]
    1d00: 10 80 02 00 20 c0 1b 18      	s.mov.b32	sreg111, 0x28010
    1d08: 00 c0 1b 02 42 be 4f 64      	v.madl.i32	vreg62, c0x1, vreg4.reuse, sreg111
    1d10: 18 00 02 00 20 00 1e 18      	s.mov.b32	sreg120, 0x20018
    1d18: 00 00 1e 02 42 fe 4f 64      	v.madl.i32	vreg63, c0x1, vreg4.reuse, sreg120
    1d20: 48 01 01 00 e4 93 ce cc      	vmem.st.b32x2.sign	vreg[58:59], [0x0 + vreg79 * 0x4] @sreg[10:11]
    1d28: 18 80 02 00 20 40 1e 18      	s.mov.b32	sreg121, 0x28018
    1d30: 00 40 1e 02 42 3e 50 64      	v.madl.i32	vreg64, c0x1, vreg4.reuse, sreg121
    1d38: 48 01 01 00 24 14 cf cc      	vmem.st.b32x2.sign	vreg[60:61], [0x0 + vreg80 * 0x4] @sreg[10:11]
    1d40: 48 01 01 00 64 94 cb cc      	vmem.st.b32x2.sign	vreg[46:47], [0x0 + vreg81 * 0x4] @sreg[10:11]
    1d48: 20 00 02 00 20 80 1e 18      	s.mov.b32	sreg122, 0x20020
    1d50: 00 80 1e 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg122
    1d58: 48 01 01 00 a4 0f cc cc      	vmem.st.b32x2.sign	vreg[48:49], [0x0 + vreg62 * 0x4] @sreg[10:11]
    1d60: 20 80 02 00 20 c0 1e 18      	s.mov.b32	sreg123, 0x28020
    1d68: 00 c0 1e 02 42 be 4d 64      	v.madl.i32	vreg54, c0x1, vreg4.reuse, sreg123
    1d70: 28 00 02 00 20 00 1f 18      	s.mov.b32	sreg124, 0x20028
    1d78: 00 00 1f 02 42 fe 4d 64      	v.madl.i32	vreg55, c0x1, vreg4.reuse, sreg124
    1d80: 48 01 01 00 e4 8f cc cc      	vmem.st.b32x2.sign	vreg[50:51], [0x0 + vreg63 * 0x4] @sreg[10:11]
    1d88: 28 80 02 00 20 40 1f 18      	s.mov.b32	sreg125, 0x28028
    1d90: 00 40 1f 02 42 3e 4e 64      	v.madl.i32	vreg56, c0x1, vreg4.reuse, sreg125
    1d98: 30 00 02 00 20 80 1f 18      	s.mov.b32	sreg126, 0x20030
    1da0: 00 80 1f 02 42 7e 4e 64      	v.madl.i32	vreg57, c0x1, vreg4.reuse, sreg126
    1da8: 48 01 01 00 24 10 cd cc      	vmem.st.b32x2.sign	vreg[52:53], [0x0 + vreg64 * 0x4] @sreg[10:11]
    1db0: 48 01 01 00 64 81 c7 cc      	vmem.st.b32x2.sign	vreg[30:31], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1db8: 48 01 01 00 a4 0d c8 cc      	vmem.st.b32x2.sign	vreg[32:33], [0x0 + vreg54 * 0x4] @sreg[10:11]
    1dc0: 30 80 02 00 20 c0 1f 18      	s.mov.b32	sreg127, 0x28030
    1dc8: 00 c0 1f 02 42 be 4b 64      	v.madl.i32	vreg46, c0x1, vreg4.reuse, sreg127
    1dd0: 38 00 02 00 20 00 22 18      	s.mov.b32	sreg136, 0x20038
    1dd8: 00 00 22 02 42 fe 4b 64      	v.madl.i32	vreg47, c0x1, vreg4.reuse, sreg136
    1de0: 48 01 01 00 e4 8d c8 cc      	vmem.st.b32x2.sign	vreg[34:35], [0x0 + vreg55 * 0x4] @sreg[10:11]
    1de8: 38 80 02 00 20 40 22 18      	s.mov.b32	sreg137, 0x28038
    1df0: 00 40 22 02 42 3e 4c 64      	v.madl.i32	vreg48, c0x1, vreg4.reuse, sreg137
    1df8: 00 00 03 00 20 80 22 18      	s.mov.b32	sreg138, 0x30000
    1e00: 00 80 22 02 42 7e 4c 64      	v.madl.i32	vreg49, c0x1, vreg4.reuse, sreg138
    1e08: 48 01 01 00 24 0e c9 cc      	vmem.st.b32x2.sign	vreg[36:37], [0x0 + vreg56 * 0x4] @sreg[10:11]
    1e10: 48 01 01 00 64 8e c5 cc      	vmem.st.b32x2.sign	vreg[22:23], [0x0 + vreg57 * 0x4] @sreg[10:11]
    1e18: 48 01 01 00 a4 0b c6 cc      	vmem.st.b32x2.sign	vreg[24:25], [0x0 + vreg46 * 0x4] @sreg[10:11]
    1e20: 00 80 03 00 20 c0 22 18      	s.mov.b32	sreg139, 0x38000
    1e28: 00 c0 22 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg139
    1e30: 08 00 03 00 20 00 23 18      	s.mov.b32	sreg140, 0x30008
    1e38: 00 00 23 02 42 be 47 64      	v.madl.i32	vreg30, c0x1, vreg4.reuse, sreg140
    1e40: 48 01 01 00 e4 8b c6 cc      	vmem.st.b32x2.sign	vreg[26:27], [0x0 + vreg47 * 0x4] @sreg[10:11]
    1e48: 08 80 03 00 20 40 23 18      	s.mov.b32	sreg141, 0x38008
    1e50: 00 40 23 02 42 fe 47 64      	v.madl.i32	vreg31, c0x1, vreg4.reuse, sreg141
    1e58: 10 00 03 00 20 80 23 18      	s.mov.b32	sreg142, 0x30010
    1e60: 00 80 23 02 42 3e 48 64      	v.madl.i32	vreg32, c0x1, vreg4.reuse, sreg142
    1e68: 48 01 01 00 24 0c c7 cc      	vmem.st.b32x2.sign	vreg[28:29], [0x0 + vreg48 * 0x4] @sreg[10:11]
    1e70: 48 01 01 00 64 8c c1 cc      	vmem.st.b32x2.sign	vreg[6:7], [0x0 + vreg49 * 0x4] @sreg[10:11]
    1e78: 48 01 01 00 64 01 c2 cc      	vmem.st.b32x2.sign	vreg[8:9], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1e80: 10 80 03 00 20 c0 23 18      	s.mov.b32	sreg143, 0x38010
    1e88: 00 c0 23 02 42 be 45 64      	v.madl.i32	vreg22, c0x1, vreg4.reuse, sreg143
    1e90: 18 00 03 00 20 00 26 18      	s.mov.b32	sreg152, 0x30018
    1e98: 00 00 26 02 42 fe 45 64      	v.madl.i32	vreg23, c0x1, vreg4.reuse, sreg152
    1ea0: 48 01 01 00 a4 87 c2 cc      	vmem.st.b32x2.sign	vreg[10:11], [0x0 + vreg30 * 0x4] @sreg[10:11]
    1ea8: 18 80 03 00 20 40 26 18      	s.mov.b32	sreg153, 0x38018
    1eb0: 00 40 26 02 42 3e 46 64      	v.madl.i32	vreg24, c0x1, vreg4.reuse, sreg153
    1eb8: 20 00 03 00 20 80 26 18      	s.mov.b32	sreg154, 0x30020
    1ec0: 00 80 26 02 42 7e 46 64      	v.madl.i32	vreg25, c0x1, vreg4.reuse, sreg154
    1ec8: 48 01 01 00 e4 07 c3 cc      	vmem.st.b32x2.sign	vreg[12:13], [0x0 + vreg31 * 0x4] @sreg[10:11]
    1ed0: 48 01 01 00 24 88 c3 cc      	vmem.st.b32x2.sign	vreg[14:15], [0x0 + vreg32 * 0x4] @sreg[10:11]
    1ed8: 48 01 01 00 a4 05 c4 cc      	vmem.st.b32x2.sign	vreg[16:17], [0x0 + vreg22 * 0x4] @sreg[10:11]
    1ee0: 20 80 03 00 20 c0 26 18      	s.mov.b32	sreg155, 0x38020
    1ee8: 00 c0 26 02 42 be 41 64      	v.madl.i32	vreg6, c0x1, vreg4.reuse, sreg155
    1ef0: 28 80 03 00 20 00 27 18      	s.mov.b32	sreg156, 0x38028
    1ef8: 00 00 27 02 42 fe 41 64      	v.madl.i32	vreg7, c0x1, vreg4.reuse, sreg156
    1f00: 48 01 01 00 e4 85 c4 cc      	vmem.st.b32x2.sign	vreg[18:19], [0x0 + vreg23 * 0x4] @sreg[10:11]
    1f08: 28 00 03 00 20 40 27 18      	s.mov.b32	sreg157, 0x30028
    1f10: 00 40 27 02 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg4.reuse, sreg157
    1f18: 30 00 03 00 20 80 27 18      	s.mov.b32	sreg158, 0x30030
    1f20: 00 80 27 02 42 3e 42 64      	v.madl.i32	vreg8, c0x1, vreg4.reuse, sreg158
    1f28: 48 01 01 00 24 06 c5 cc      	vmem.st.b32x2.sign	vreg[20:21], [0x0 + vreg24 * 0x4] @sreg[10:11]
    1f30: 30 80 03 00 20 c0 27 18      	s.mov.b32	sreg159, 0x38030
    1f38: 00 c0 27 02 42 7e 42 64      	v.madl.i32	vreg9, c0x1, vreg4.reuse, sreg159
    1f40: 38 00 03 00 20 00 2a 18      	s.mov.b32	sreg168, 0x30038
    1f48: 00 00 2a 02 42 be 42 64      	v.madl.i32	vreg10, c0x1, vreg4.reuse, sreg168
    1f50: 48 01 01 00 64 86 c9 cc      	vmem.st.b32x2.sign	vreg[38:39], [0x0 + vreg25 * 0x4] @sreg[10:11]
    1f58: 38 80 03 00 20 40 2a 18      	s.mov.b32	sreg169, 0x38038
    1f60: 00 40 2a 02 40 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg4, sreg169
    1f68: 48 01 01 00 a4 01 ca cc      	vmem.st.b32x2.sign	vreg[40:41], [0x0 + vreg6 * 0x4] @sreg[10:11]
    1f70: 48 01 01 00 64 81 ca cc      	vmem.st.b32x2.sign	vreg[42:43], [0x0 + vreg5 * 0x4] @sreg[10:11]
    1f78: 48 01 01 00 e4 01 cb cc      	vmem.st.b32x2.sign	vreg[44:45], [0x0 + vreg7 * 0x4] @sreg[10:11]
    1f80: 48 01 01 00 24 82 d1 cc      	vmem.st.b32x2.sign	vreg[70:71], [0x0 + vreg8 * 0x4] @sreg[10:11]
    1f88: 48 01 01 00 64 02 d2 cc      	vmem.st.b32x2.sign	vreg[72:73], [0x0 + vreg9 * 0x4] @sreg[10:11]
    1f90: 48 01 01 00 a4 82 d2 cc      	vmem.st.b32x2.sign	vreg[74:75], [0x0 + vreg10 * 0x4] @sreg[10:11]
    1f98: 48 01 01 00 24 01 d3 cc      	vmem.st.b32x2.sign	vreg[76:77], [0x0 + vreg4 * 0x4] @sreg[10:11]
    1fa0: 00 00 00 00 00 00 80 7f      	simt.exit

0000000000001fa8 <BB0_20>:
    1fa8: 00 00 00 00 00 00 00 08      	s.nop
    1fb0: fe ff 0f 30 20 00 00 09      	s.cbr	0xffffe <BB0_20>
    1fb8: 00 00 00 00 00 00 00 08      	s.nop
    1fc0: 00 00 00 00 00 00 00 08      	s.nop
    1fc8: 00 00 00 00 00 00 00 08      	s.nop
    1fd0: 00 00 00 00 00 00 00 08      	s.nop
    1fd8: 00 00 00 00 00 00 00 08      	s.nop
    1fe0: 00 00 00 00 00 00 00 08      	s.nop
    1fe8: 00 00 00 00 00 00 00 08      	s.nop
    1ff0: 00 00 00 00 00 00 00 08      	s.nop
    1ff8: 00 00 00 00 00 00 00 08      	s.nop
    2000: 00 00 00 00 00 00 00 08      	s.nop
    2008: 00 00 00 00 00 00 00 08      	s.nop
    2010: 00 00 00 00 00 00 00 08      	s.nop
    2018: 00 00 00 00 00 00 00 08      	s.nop
    2020: 00 00 00 00 00 00 00 08      	s.nop
    2028: 00 00 00 00 00 00 00 08      	s.nop
    2030: 00 00 00 00 00 00 00 08      	s.nop
    2038: 00 00 00 00 00 00 00 08      	s.nop
    2040: 00 00 00 00 00 00 00 08      	s.nop
    2048: 00 00 00 00 00 00 00 08      	s.nop
