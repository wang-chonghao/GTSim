kernel.hgbin:	file format ELF64-ppu

ELF FILE 1:


Disassembly of section .text.kernel.kernel_kernel:

0000000000000000 <kernel_kernel>:
       0: 00 00 00 00 20 40 80 56      	v.mov.alllane.b32	vreg1, 0x0
       8: 00 00 00 00 20 80 80 56      	v.mov.alllane.b32	vreg2, 0x0
      10: 00 00 00 00 20 c0 00 50      	v.mov.b32	vreg3, 0x0
      18: 00 00 00 00 00 09 c1 57      	v.tid.init	vreg4, sreg[36:37]
      20: 00 00 00 00 80 01 05 1a      	s.mov.b64	sreg[20:21], sreg[6:7]
      28: ff 0f 00 00 20 01 17 9a      	v.and.b32	vreg92, vreg4, 0xfff
      30: 08 00 00 00 e0 89 81 28      	s.shll.b32	sreg6, sreg39, 0x8
      38: 20 00 00 00 20 97 40 b8      	v.mov.v2s	sreg2, vreg92, 0x20
      40: 00 00 00 00 20 40 01 18      	s.mov.b32	sreg5, 0x0
      48: ff ff 01 00 60 45 05 26      	s.and.b32	sreg21, sreg21, 0x1ffff
      50: 00 20 00 00 20 c0 06 18      	s.mov.b32	sreg27, 0x2000
      58: 00 00 7f 00 20 80 06 18      	s.mov.b32	sreg26, 0x7f0000
      60: 05 00 00 00 a0 00 41 28      	s.shra.i32	sreg4, sreg2, 0x5
      68: 0b 00 00 00 20 c1 80 28      	s.shll.b32	sreg3, sreg4, 0xb
      70: 00 00 80 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg3
      78: 04 00 00 00 20 01 81 28      	s.shll.b32	sreg4, sreg4, 0x4
      80: 00 00 00 02 80 81 45 20      	s.add.i32	sreg22, sreg6, sreg4
      88: ff 1f 00 00 20 40 06 18      	s.mov.b32	sreg25, 0x1fff
      90: ff 0f 00 00 20 c0 05 18      	s.mov.b32	sreg23, 0xfff
      98: 00 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x0
      a0: 00 00 00 00 c0 80 3c 18      	s.mov.b32	x0, sreg3
      a8: 00 00 00 02 20 80 01 18      	s.mov.b32	sreg6, 0x2000000
      b0: 0f 00 00 00 20 00 01 18      	s.mov.b32	sreg4, 0xf
      b8: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
      c0: 00 00 00 00 00 02 03 1a      	s.mov.b64	sreg[12:13], sreg[8:9]
      c8: 09 00 00 00 a0 89 83 28      	s.shll.b32	sreg14, sreg38, 0x9
      d0: ff ff 01 00 60 43 03 26      	s.and.b32	sreg13, sreg13, 0x1ffff
      d8: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
      e0: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
      e8: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
      f0: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
      f8: 00 40 00 00 20 00 07 18      	s.mov.b32	sreg28, 0x4000
     100: 00 00 00 00 20 c0 04 50      	v.mov.b32	vreg19, 0x0
     108: 01 00 10 00 20 40 07 18      	s.mov.b32	sreg29, 0x100001
     110: 00 00 00 00 20 80 04 50      	v.mov.b32	vreg18, 0x0
     118: 00 00 00 00 20 40 04 50      	v.mov.b32	vreg17, 0x0
     120: 00 00 00 00 20 00 04 50      	v.mov.b32	vreg16, 0x0
     128: 00 00 00 00 20 c0 03 50      	v.mov.b32	vreg15, 0x0
     130: 00 00 00 00 20 80 03 50      	v.mov.b32	vreg14, 0x0
     138: 05 02 00 00 a0 40 02 2e      	s.bfe.b32	sreg9, sreg2, 0x205
     140: 07 00 00 00 a0 80 40 28      	s.shra.i32	sreg2, sreg2, 0x7
     148: 0c 00 00 00 60 c2 81 28      	s.shll.b32	sreg7, sreg9, 0xc
     150: 0a 00 00 00 a0 00 82 28      	s.shll.b32	sreg8, sreg2, 0xa
     158: 00 00 00 04 c0 01 42 20      	s.add.i32	sreg8, sreg7, sreg8
     160: 01 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x1
     168: 00 00 00 04 00 3e 42 20      	s.add.i32	sreg8, c0x0, sreg8
     170: 00 00 01 00 20 02 42 20      	s.add.i32	sreg8, sreg8, 0x10000
     178: 07 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x7
     180: 00 00 00 07 40 02 44 26      	s.or.b32	sreg16, sreg9, sreg14
     188: 04 00 00 00 a0 80 83 28      	s.shll.b32	sreg14, sreg2, 0x4
     190: 00 00 00 00 00 82 3c 18      	s.mov.b32	x0, sreg8
     198: 81 01 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[4:11]
     1a0: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     1a8: 80 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x80
     1b0: 00 00 00 00 20 40 03 50      	v.mov.b32	vreg13, 0x0
     1b8: 00 00 00 00 20 00 03 50      	v.mov.b32	vreg12, 0x0
     1c0: 00 00 00 00 20 c0 0c 50      	v.mov.b32	vreg51, 0x0
     1c8: 00 00 00 00 20 80 0c 50      	v.mov.b32	vreg50, 0x0
     1d0: 00 00 00 00 20 40 0c 50      	v.mov.b32	vreg49, 0x0
     1d8: 00 00 00 00 20 00 0c 50      	v.mov.b32	vreg48, 0x0
     1e0: 00 00 00 00 20 c0 0b 50      	v.mov.b32	vreg47, 0x0
     1e8: 00 00 00 00 20 80 0b 50      	v.mov.b32	vreg46, 0x0
     1f0: 00 00 00 00 20 40 0b 50      	v.mov.b32	vreg45, 0x0
     1f8: 00 00 00 00 20 00 0b 50      	v.mov.b32	vreg44, 0x0
     200: 00 00 00 00 20 c0 14 50      	v.mov.b32	vreg83, 0x0
     208: 00 00 00 00 20 80 14 50      	v.mov.b32	vreg82, 0x0
     210: 00 00 00 00 20 40 14 50      	v.mov.b32	vreg81, 0x0
     218: 0c 00 00 00 a0 40 82 28      	s.shll.b32	sreg9, sreg2, 0xc
     220: 40 00 00 00 a0 83 43 20      	s.add.i32	sreg14, sreg14, 0x40
     228: 00 00 00 00 20 00 14 50      	v.mov.b32	vreg80, 0x0
     230: 00 00 00 00 20 c0 13 50      	v.mov.b32	vreg79, 0x0
     238: 00 00 00 00 20 80 13 50      	v.mov.b32	vreg78, 0x0
     240: 00 00 00 00 20 40 13 50      	v.mov.b32	vreg77, 0x0
     248: 00 00 00 00 20 00 13 50      	v.mov.b32	vreg76, 0x0
     250: 00 00 00 00 20 40 19 50      	v.mov.b32	vreg101, 0x0
     258: 00 00 00 00 20 00 19 50      	v.mov.b32	vreg100, 0x0
     260: 00 00 00 00 20 c0 18 50      	v.mov.b32	vreg99, 0x0
     268: 00 00 00 00 20 80 18 50      	v.mov.b32	vreg98, 0x0
     270: 00 00 00 00 20 40 18 50      	v.mov.b32	vreg97, 0x0
     278: 00 00 00 00 20 00 18 50      	v.mov.b32	vreg96, 0x0
     280: 00 00 00 00 20 c0 17 50      	v.mov.b32	vreg95, 0x0
     288: 00 00 00 00 20 80 17 50      	v.mov.b32	vreg94, 0x0
     290: 00 00 00 00 20 40 1b 50      	v.mov.b32	vreg109, 0x0
     298: 00 00 00 00 20 00 1b 50      	v.mov.b32	vreg108, 0x0
     2a0: 00 00 00 00 20 c0 1a 50      	v.mov.b32	vreg107, 0x0
     2a8: 00 00 00 00 20 80 1a 50      	v.mov.b32	vreg106, 0x0
     2b0: 00 00 00 00 20 40 1a 50      	v.mov.b32	vreg105, 0x0
     2b8: 00 00 00 00 20 00 1a 50      	v.mov.b32	vreg104, 0x0
     2c0: 00 00 00 00 20 c0 19 50      	v.mov.b32	vreg103, 0x0
     2c8: 00 00 00 00 20 80 19 50      	v.mov.b32	vreg102, 0x0
     2d0: 00 00 00 00 20 40 1d 50      	v.mov.b32	vreg117, 0x0
     2d8: 00 00 00 00 20 00 1d 50      	v.mov.b32	vreg116, 0x0
     2e0: 00 00 00 00 20 c0 1c 50      	v.mov.b32	vreg115, 0x0
     2e8: 00 00 00 00 20 80 1c 50      	v.mov.b32	vreg114, 0x0
     2f0: 00 00 00 00 20 40 1c 50      	v.mov.b32	vreg113, 0x0
     2f8: 00 00 00 00 20 00 1c 50      	v.mov.b32	vreg112, 0x0
     300: 00 00 00 00 20 c0 1b 50      	v.mov.b32	vreg111, 0x0
     308: 00 00 00 00 20 80 1b 50      	v.mov.b32	vreg110, 0x0
     310: 00 00 00 00 20 40 1f 50      	v.mov.b32	vreg125, 0x0
     318: 00 00 00 00 20 00 1f 50      	v.mov.b32	vreg124, 0x0
     320: 00 00 00 00 20 c0 1e 50      	v.mov.b32	vreg123, 0x0
     328: 00 00 00 00 20 80 1e 50      	v.mov.b32	vreg122, 0x0
     330: 00 00 00 00 20 40 1e 50      	v.mov.b32	vreg121, 0x0
     338: 00 00 00 00 20 00 1e 50      	v.mov.b32	vreg120, 0x0
     340: 00 00 00 00 20 c0 1d 50      	v.mov.b32	vreg119, 0x0
     348: 00 00 00 00 20 80 1d 50      	v.mov.b32	vreg118, 0x0
     350: 00 00 00 00 20 40 21 50      	v.mov.b32	vreg133, 0x0
     358: 00 00 00 00 20 00 21 50      	v.mov.b32	vreg132, 0x0
     360: 00 00 00 00 20 c0 20 50      	v.mov.b32	vreg131, 0x0
     368: 00 00 00 00 20 80 20 50      	v.mov.b32	vreg130, 0x0
     370: 00 00 00 00 20 40 20 50      	v.mov.b32	vreg129, 0x0
     378: 00 00 00 00 20 00 20 50      	v.mov.b32	vreg128, 0x0
     380: 00 00 00 00 20 c0 1f 50      	v.mov.b32	vreg127, 0x0
     388: 00 00 00 00 20 80 1f 50      	v.mov.b32	vreg126, 0x0
     390: 00 00 00 00 20 00 15 50      	v.mov.b32	vreg84, 0x0
     398: 00 00 00 00 20 40 15 50      	v.mov.b32	vreg85, 0x0
     3a0: 00 00 00 00 20 80 15 50      	v.mov.b32	vreg86, 0x0
     3a8: 00 00 00 00 20 c0 15 50      	v.mov.b32	vreg87, 0x0
     3b0: 00 00 00 00 20 00 16 50      	v.mov.b32	vreg88, 0x0
     3b8: 00 00 00 00 20 40 16 50      	v.mov.b32	vreg89, 0x0
     3c0: 00 00 00 00 20 80 16 50      	v.mov.b32	vreg90, 0x0
     3c8: 00 00 00 00 20 c0 16 50      	v.mov.b32	vreg91, 0x0
     3d0: 00 00 00 00 20 00 11 50      	v.mov.b32	vreg68, 0x0
     3d8: 00 00 00 00 20 40 11 50      	v.mov.b32	vreg69, 0x0
     3e0: 00 00 00 00 20 80 11 50      	v.mov.b32	vreg70, 0x0
     3e8: 00 00 00 00 20 c0 11 50      	v.mov.b32	vreg71, 0x0
     3f0: 00 00 00 00 20 00 12 50      	v.mov.b32	vreg72, 0x0
     3f8: 00 00 00 00 20 40 12 50      	v.mov.b32	vreg73, 0x0
     400: 00 00 00 00 20 80 12 50      	v.mov.b32	vreg74, 0x0
     408: 00 00 00 00 20 c0 12 50      	v.mov.b32	vreg75, 0x0
     410: 00 00 00 00 20 00 0f 50      	v.mov.b32	vreg60, 0x0
     418: 00 00 00 00 20 40 0f 50      	v.mov.b32	vreg61, 0x0
     420: 00 00 00 00 20 80 0f 50      	v.mov.b32	vreg62, 0x0
     428: 00 00 00 00 20 c0 0f 50      	v.mov.b32	vreg63, 0x0
     430: 00 00 00 00 20 00 10 50      	v.mov.b32	vreg64, 0x0
     438: 00 00 00 00 20 40 10 50      	v.mov.b32	vreg65, 0x0
     440: 00 00 00 00 20 80 10 50      	v.mov.b32	vreg66, 0x0
     448: 00 00 00 00 20 c0 10 50      	v.mov.b32	vreg67, 0x0
     450: 00 00 00 00 20 00 0d 50      	v.mov.b32	vreg52, 0x0
     458: 00 00 00 00 20 40 0d 50      	v.mov.b32	vreg53, 0x0
     460: 00 00 00 00 20 80 0d 50      	v.mov.b32	vreg54, 0x0
     468: 00 00 00 00 20 c0 0d 50      	v.mov.b32	vreg55, 0x0
     470: 00 00 00 00 20 00 0e 50      	v.mov.b32	vreg56, 0x0
     478: 00 00 00 00 20 40 0e 50      	v.mov.b32	vreg57, 0x0
     480: 00 00 00 00 20 80 0e 50      	v.mov.b32	vreg58, 0x0
     488: 00 00 00 00 20 c0 0e 50      	v.mov.b32	vreg59, 0x0
     490: 00 00 00 00 20 00 09 50      	v.mov.b32	vreg36, 0x0
     498: 00 00 00 00 20 40 09 50      	v.mov.b32	vreg37, 0x0
     4a0: 00 00 00 00 20 80 09 50      	v.mov.b32	vreg38, 0x0
     4a8: 00 00 00 00 20 c0 09 50      	v.mov.b32	vreg39, 0x0
     4b0: 00 00 00 00 20 00 0a 50      	v.mov.b32	vreg40, 0x0
     4b8: 00 00 00 00 20 40 0a 50      	v.mov.b32	vreg41, 0x0
     4c0: 00 00 00 00 20 80 0a 50      	v.mov.b32	vreg42, 0x0
     4c8: 00 00 00 00 20 c0 0a 50      	v.mov.b32	vreg43, 0x0
     4d0: 00 00 00 00 20 00 07 50      	v.mov.b32	vreg28, 0x0
     4d8: 00 00 00 00 20 40 07 50      	v.mov.b32	vreg29, 0x0
     4e0: 00 00 00 00 20 80 07 50      	v.mov.b32	vreg30, 0x0
     4e8: 00 00 00 00 20 c0 07 50      	v.mov.b32	vreg31, 0x0
     4f0: 00 00 00 00 20 00 08 50      	v.mov.b32	vreg32, 0x0
     4f8: 00 00 00 00 20 40 08 50      	v.mov.b32	vreg33, 0x0
     500: 00 00 00 00 20 80 08 50      	v.mov.b32	vreg34, 0x0
     508: 00 00 00 00 20 c0 08 50      	v.mov.b32	vreg35, 0x0
     510: 00 00 00 00 20 00 05 50      	v.mov.b32	vreg20, 0x0
     518: 00 00 00 00 20 40 05 50      	v.mov.b32	vreg21, 0x0
     520: 00 00 00 00 20 80 05 50      	v.mov.b32	vreg22, 0x0
     528: 00 00 00 00 20 c0 05 50      	v.mov.b32	vreg23, 0x0
     530: 00 00 00 00 20 00 06 50      	v.mov.b32	vreg24, 0x0
     538: 00 00 00 00 20 40 06 50      	v.mov.b32	vreg25, 0x0
     540: 00 00 00 00 20 80 06 50      	v.mov.b32	vreg26, 0x0
     548: 00 00 00 00 20 c0 06 50      	v.mov.b32	vreg27, 0x0
     550: 00 00 00 00 20 00 01 50      	v.mov.b32	vreg4, 0x0
     558: 00 00 00 00 20 40 01 50      	v.mov.b32	vreg5, 0x0
     560: 00 00 00 00 20 80 01 50      	v.mov.b32	vreg6, 0x0
     568: 00 00 00 00 20 c0 01 50      	v.mov.b32	vreg7, 0x0
     570: 00 00 00 00 20 00 02 50      	v.mov.b32	vreg8, 0x0
     578: 00 00 00 00 20 40 02 50      	v.mov.b32	vreg9, 0x0
     580: 00 00 00 00 20 80 02 50      	v.mov.b32	vreg10, 0x0
     588: 00 00 00 00 20 c0 02 50      	v.mov.b32	vreg11, 0x0

0000000000000590 <BB0_1>:
     590: 01 00 00 00 20 87 80 28      	s.shll.b32	sreg2, sreg28, 0x1
     598: 00 80 00 00 a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x8000
     5a0: 00 c0 ff ff 20 87 47 20      	s.add.i32	sreg30, sreg28, 0xffffc000
     5a8: 00 00 00 01 c0 c0 47 20      	s.add.i32	sreg31, sreg3, sreg2
     5b0: 00 00 00 00 00 00 00 08      	s.nop
     5b8: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     5c0: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     5c8: 00 40 00 00 a0 87 07 26      	s.and.b32	sreg30, sreg30, 0x4000
     5d0: 00 00 00 00 c0 87 3c 18      	s.mov.b32	x0, sreg31
     5d8: 00 00 00 01 00 82 40 20      	s.add.i32	sreg2, sreg8, sreg2
     5e0: 00 00 80 03 80 c7 48 26      	s.or.b32	sreg35, sreg30, sreg7
     5e8: 00 00 80 04 80 87 47 20      	s.add.i32	sreg30, sreg30, sreg9
     5f0: 01 00 00 00 a0 87 87 28      	s.shll.b32	sreg30, sreg30, 0x1
     5f8: 01 00 00 00 e0 c8 87 28      	s.shll.b32	sreg31, sreg35, 0x1
     600: 00 00 00 0f 00 be 47 20      	s.add.i32	sreg30, c0x0, sreg30
     608: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
     610: 00 00 01 00 a0 47 4b 20      	s.add.i32	sreg45, sreg30, 0x10000
     618: 20 00 01 00 a0 87 4b 20      	s.add.i32	sreg46, sreg30, 0x10020
     620: 40 00 01 00 a0 c7 4b 20      	s.add.i32	sreg47, sreg30, 0x10040
     628: 60 00 01 00 a0 07 4c 20      	s.add.i32	sreg48, sreg30, 0x10060
     630: 04 00 00 00 60 4b 0b 28      	s.shrl.b32	sreg45, sreg45, 0x4
     638: 04 00 00 00 a0 8b 0b 28      	s.shrl.b32	sreg46, sreg46, 0x4
     640: 04 00 00 00 e0 cb 0b 28      	s.shrl.b32	sreg47, sreg47, 0x4
     648: 04 00 00 00 20 0c 0c 28      	s.shrl.b32	sreg48, sreg48, 0x4
     650: 00 08 01 00 a0 47 4f 20      	s.add.i32	sreg61, sreg30, 0x10800
     658: 20 08 01 00 a0 87 4f 20      	s.add.i32	sreg62, sreg30, 0x10820
     660: 40 08 01 00 a0 c7 4f 20      	s.add.i32	sreg63, sreg30, 0x10840
     668: 60 08 01 00 a0 07 50 20      	s.add.i32	sreg64, sreg30, 0x10860
     670: 04 00 00 00 60 4f 0f 28      	s.shrl.b32	sreg61, sreg61, 0x4
     678: 04 00 00 00 a0 8f 0f 28      	s.shrl.b32	sreg62, sreg62, 0x4
     680: 04 00 00 00 e0 cf 0f 28      	s.shrl.b32	sreg63, sreg63, 0x4
     688: 00 00 00 00 80 80 3c 18      	s.mov.b32	x0, sreg2
     690: 81 01 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[4:11]
     698: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     6a0: 00 00 80 0f 00 be 40 20      	s.add.i32	sreg2, c0x0, sreg31
     6a8: 00 08 00 00 a0 c0 48 20      	s.add.i32	sreg35, sreg2, 0x800
     6b0: 00 10 00 00 a0 40 4a 20      	s.add.i32	sreg41, sreg2, 0x1000
     6b8: 00 18 00 00 a0 00 4b 20      	s.add.i32	sreg44, sreg2, 0x1800
     6c0: 01 00 00 00 00 40 f0 08      	s.wait	commit_group(1)
     6c8: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     6d0: 04 00 00 00 a0 c0 07 28      	s.shrl.b32	sreg31, sreg2, 0x4
     6d8: 04 00 00 00 e0 c8 08 28      	s.shrl.b32	sreg35, sreg35, 0x4
     6e0: 04 00 00 00 60 4a 0a 28      	s.shrl.b32	sreg41, sreg41, 0x4
     6e8: 04 00 00 00 20 0b 0b 28      	s.shrl.b32	sreg44, sreg44, 0x4
     6f0: 20 00 00 00 a0 40 4c 20      	s.add.i32	sreg49, sreg2, 0x20
     6f8: 20 08 00 00 a0 80 4e 20      	s.add.i32	sreg58, sreg2, 0x820
     700: 20 10 00 00 a0 c0 4e 20      	s.add.i32	sreg59, sreg2, 0x1020
     708: 20 18 00 00 a0 00 4f 20      	s.add.i32	sreg60, sreg2, 0x1820
     710: a0 03 00 1f 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg31] @sreg29
     718: 04 00 00 00 60 4c 0c 28      	s.shrl.b32	sreg49, sreg49, 0x4
     720: a0 03 00 23 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg35] @sreg29
     728: 04 00 00 00 a0 8e 0e 28      	s.shrl.b32	sreg58, sreg58, 0x4
     730: a0 03 00 29 00 80 e3 ee      	tsm.ld.swzl.b32x4.trans0	vreg[142:145], [sreg41] @sreg29
     738: 04 00 00 00 e0 ce 0e 28      	s.shrl.b32	sreg59, sreg59, 0x4
     740: a0 03 00 2c 00 80 e4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[146:149], [sreg44] @sreg29
     748: 04 00 00 00 20 0f 0f 28      	s.shrl.b32	sreg60, sreg60, 0x4
     750: a0 03 04 2d 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg45] @sreg29
     758: 04 00 00 00 20 10 10 28      	s.shrl.b32	sreg64, sreg64, 0x4
     760: a0 03 04 2e 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg46] @sreg29
     768: 40 00 00 00 a0 40 50 20      	s.add.i32	sreg65, sreg2, 0x40
     770: a0 03 04 2f 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg47] @sreg29
     778: 40 08 00 00 a0 80 50 20      	s.add.i32	sreg66, sreg2, 0x840
     780: a0 03 04 30 01 80 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[162:165], [sreg48] @sreg29
     788: 40 10 00 00 a0 c0 50 20      	s.add.i32	sreg67, sreg2, 0x1040
     790: a0 03 00 31 00 80 e9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[166:169], [sreg49] @sreg29
     798: 40 18 00 00 a0 00 51 20      	s.add.i32	sreg68, sreg2, 0x1840
     7a0: a0 03 00 3a 00 80 ea ee      	tsm.ld.swzl.b32x4.trans0	vreg[170:173], [sreg58] @sreg29
     7a8: 00 10 01 00 a0 47 51 20      	s.add.i32	sreg69, sreg30, 0x11000
     7b0: a0 03 00 3b 00 80 eb ee      	tsm.ld.swzl.b32x4.trans0	vreg[174:177], [sreg59] @sreg29
     7b8: 20 10 01 00 a0 87 51 20      	s.add.i32	sreg70, sreg30, 0x11020
     7c0: a0 03 00 3c 00 80 ec ee      	tsm.ld.swzl.b32x4.trans0	vreg[178:181], [sreg60] @sreg29
     7c8: 40 10 01 00 a0 c7 51 20      	s.add.i32	sreg71, sreg30, 0x11040
     7d0: a0 03 04 3d 01 80 ed ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[182:185], [sreg61] @sreg29
     7d8: 60 10 01 00 a0 07 52 20      	s.add.i32	sreg72, sreg30, 0x11060
     7e0: a0 03 04 3e 01 80 ee ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[186:189], [sreg62] @sreg29
     7e8: 04 00 00 00 60 50 10 28      	s.shrl.b32	sreg65, sreg65, 0x4
     7f0: a0 03 04 3f 01 80 ef ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[190:193], [sreg63] @sreg29
     7f8: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     800: 00 84 5f cb 85 a1 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[134:137].reuse, vreg[150:153], vreg[126:133]
     808: a0 03 04 40 01 80 f0 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[194:197], [sreg64] @sreg29
     810: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     818: 00 84 5d cd 85 a1 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[134:137].reuse, vreg[154:157], vreg[118:125]
     820: a0 03 00 41 00 80 f1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[198:201], [sreg65] @sreg29
     828: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     830: 00 84 5b cf 85 a1 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[134:137].reuse, vreg[158:161], vreg[110:117]
     838: 04 00 00 00 a0 90 10 28      	s.shrl.b32	sreg66, sreg66, 0x4
     840: a0 03 00 42 00 80 f2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[202:205], [sreg66] @sreg29
     848: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     850: 00 84 59 d1 84 a1 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[134:137], vreg[162:165], vreg[102:109]
     858: 04 00 00 00 e0 d0 10 28      	s.shrl.b32	sreg67, sreg67, 0x4
     860: a0 03 00 43 00 80 f3 ee      	tsm.ld.swzl.b32x4.trans0	vreg[206:209], [sreg67] @sreg29
     868: 00 84 57 cb 85 a2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[138:141].reuse, vreg[150:153], vreg[94:101]
     870: 04 00 00 00 20 11 11 28      	s.shrl.b32	sreg68, sreg68, 0x4
     878: a0 03 00 44 00 80 f4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[210:213], [sreg68] @sreg29
     880: 00 04 53 cd 85 22 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[138:141].reuse, vreg[154:157], vreg[76:83]
     888: 04 00 00 00 60 51 11 28      	s.shrl.b32	sreg69, sreg69, 0x4
     890: a0 03 04 45 01 80 f5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[214:217], [sreg69] @sreg29
     898: 00 04 4b cf 85 22 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[138:141].reuse, vreg[158:161], vreg[44:51]
     8a0: 04 00 00 00 a0 91 11 28      	s.shrl.b32	sreg70, sreg70, 0x4
     8a8: a0 03 04 46 01 80 f6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[218:221], [sreg70] @sreg29
     8b0: 00 04 43 d1 84 22 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[138:141], vreg[162:165], vreg[12:19]
     8b8: 04 00 00 00 e0 d1 11 28      	s.shrl.b32	sreg71, sreg71, 0x4
     8c0: a0 03 04 47 01 80 f7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[222:225], [sreg71] @sreg29
     8c8: 00 04 55 cb 85 23 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[142:145].reuse, vreg[150:153], vreg[84:91]
     8d0: 04 00 00 00 20 12 12 28      	s.shrl.b32	sreg72, sreg72, 0x4
     8d8: a0 03 04 48 01 80 f8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[226:229], [sreg72] @sreg29
     8e0: 00 04 51 cd 85 23 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[142:145].reuse, vreg[154:157], vreg[68:75]
     8e8: 60 00 00 00 a0 40 52 20      	s.add.i32	sreg73, sreg2, 0x60
     8f0: 00 04 4f cf 85 23 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[142:145].reuse, vreg[158:161], vreg[60:67]
     8f8: 60 08 00 00 a0 80 52 20      	s.add.i32	sreg74, sreg2, 0x860
     900: 00 04 4d d1 84 23 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[142:145], vreg[162:165], vreg[52:59]
     908: 60 10 00 00 a0 c0 52 20      	s.add.i32	sreg75, sreg2, 0x1060
     910: 00 04 49 cb 85 24 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[146:149].reuse, vreg[150:153], vreg[36:43]
     918: 60 18 00 00 a0 80 40 20      	s.add.i32	sreg2, sreg2, 0x1860
     920: 00 04 47 cd 85 24 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[146:149].reuse, vreg[154:157], vreg[28:35]
     928: 00 18 01 00 a0 07 53 20      	s.add.i32	sreg76, sreg30, 0x11800
     930: 00 04 45 cf 85 24 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[146:149].reuse, vreg[158:161], vreg[20:27]
     938: 20 18 01 00 a0 47 53 20      	s.add.i32	sreg77, sreg30, 0x11820
     940: 00 04 41 d1 84 24 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[146:149], vreg[162:165], vreg[4:11]
     948: 40 18 01 00 a0 87 53 20      	s.add.i32	sreg78, sreg30, 0x11840
     950: 0b 00 00 00 00 40 c0 08      	s.wait	tsmcnt(11)
     958: 00 84 5f db 85 a9 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[166:169].reuse, vreg[182:185], vreg[126:133]
     960: 60 18 01 00 a0 87 47 20      	s.add.i32	sreg30, sreg30, 0x11860
     968: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     970: 00 84 5d dd 85 a9 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[166:169].reuse, vreg[186:189], vreg[118:125]
     978: 04 00 00 00 60 52 12 28      	s.shrl.b32	sreg73, sreg73, 0x4
     980: a0 03 00 49 00 80 f9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[230:233], [sreg73] @sreg29
     988: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     990: 00 84 5b df 85 a9 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[166:169].reuse, vreg[190:193], vreg[110:117]
     998: 04 00 00 00 a0 92 12 28      	s.shrl.b32	sreg74, sreg74, 0x4
     9a0: a0 03 00 4a 00 80 fa ee      	tsm.ld.swzl.b32x4.trans0	vreg[234:237], [sreg74] @sreg29
     9a8: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     9b0: 00 84 59 e1 84 a9 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[166:169], vreg[194:197], vreg[102:109]
     9b8: 04 00 00 00 e0 d2 12 28      	s.shrl.b32	sreg75, sreg75, 0x4
     9c0: a0 03 00 4b 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg75] @sreg29
     9c8: 00 84 57 db 85 aa d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[170:173].reuse, vreg[182:185], vreg[94:101]
     9d0: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
     9d8: a0 03 00 02 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg2] @sreg29
     9e0: 00 04 53 dd 85 2a d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[170:173].reuse, vreg[186:189], vreg[76:83]
     9e8: 04 00 00 00 20 13 13 28      	s.shrl.b32	sreg76, sreg76, 0x4
     9f0: a0 03 04 4c 01 80 e3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[142:145], [sreg76] @sreg29
     9f8: 00 04 4b df 85 2a cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[170:173].reuse, vreg[190:193], vreg[44:51]
     a00: 04 00 00 00 60 53 13 28      	s.shrl.b32	sreg77, sreg77, 0x4
     a08: a0 03 04 4d 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg77] @sreg29
     a10: 00 04 43 e1 84 2a c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[170:173], vreg[194:197], vreg[12:19]
     a18: 04 00 00 00 a0 93 13 28      	s.shrl.b32	sreg78, sreg78, 0x4
     a20: a0 03 04 4e 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg78] @sreg29
     a28: 00 04 55 db 85 2b d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[174:177].reuse, vreg[182:185], vreg[84:91]
     a30: 04 00 00 00 a0 87 07 28      	s.shrl.b32	sreg30, sreg30, 0x4
     a38: a0 03 04 1e 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg30] @sreg29
     a40: 00 04 51 dd 85 2b d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[174:177].reuse, vreg[186:189], vreg[68:75]
     a48: 80 00 00 00 20 06 46 20      	s.add.i32	sreg24, sreg24, 0x80
     a50: 00 04 4f df 85 2b cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[174:177].reuse, vreg[190:193], vreg[60:67]
     a58: 00 40 00 00 20 07 47 20      	s.add.i32	sreg28, sreg28, 0x4000
     a60: 00 04 4d e1 84 2b cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[174:177], vreg[194:197], vreg[52:59]
     a68: 00 a0 00 00 20 46 c4 2f      	s.cmp.eq.i32	sreg2, sreg24, 0x2000
     a70: 00 04 49 db 85 2c c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[178:181].reuse, vreg[182:185], vreg[36:43]
     a78: 40 00 00 00 a0 83 43 20      	s.add.i32	sreg14, sreg14, 0x40
     a80: 00 04 47 dd 85 2c c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[178:181].reuse, vreg[186:189], vreg[28:35]
     a88: 00 04 45 df 85 2c c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[178:181].reuse, vreg[190:193], vreg[20:27]
     a90: 00 04 41 e1 84 2c c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[178:181], vreg[194:197], vreg[4:11]
     a98: 0b 00 00 00 00 40 c0 08      	s.wait	tsmcnt(11)
     aa0: 00 84 5f eb 85 b1 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[198:201].reuse, vreg[214:217], vreg[126:133]
     aa8: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     ab0: 00 84 5d ed 85 b1 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[198:201].reuse, vreg[218:221], vreg[118:125]
     ab8: 09 00 00 00 00 40 c0 08      	s.wait	tsmcnt(9)
     ac0: 00 84 5b ef 85 b1 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[198:201].reuse, vreg[222:225], vreg[110:117]
     ac8: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     ad0: 00 84 59 f1 84 b1 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[198:201], vreg[226:229], vreg[102:109]
     ad8: 00 84 57 eb 85 b2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[202:205].reuse, vreg[214:217], vreg[94:101]
     ae0: 00 04 53 ed 85 32 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[202:205].reuse, vreg[218:221], vreg[76:83]
     ae8: 00 04 4b ef 85 32 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[202:205].reuse, vreg[222:225], vreg[44:51]
     af0: 00 04 43 f1 84 32 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[202:205], vreg[226:229], vreg[12:19]
     af8: 00 04 55 eb 85 33 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[206:209].reuse, vreg[214:217], vreg[84:91]
     b00: 00 04 51 ed 85 33 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[206:209].reuse, vreg[218:221], vreg[68:75]
     b08: 00 04 4f ef 85 33 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[206:209].reuse, vreg[222:225], vreg[60:67]
     b10: 00 04 4d f1 84 33 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[206:209], vreg[226:229], vreg[52:59]
     b18: 00 04 49 eb 85 34 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[210:213].reuse, vreg[214:217], vreg[36:43]
     b20: 00 04 47 ed 85 34 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[210:213].reuse, vreg[218:221], vreg[28:35]
     b28: 00 04 45 ef 85 34 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[210:213].reuse, vreg[222:225], vreg[20:27]
     b30: 00 04 41 f1 84 34 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[210:213], vreg[226:229], vreg[4:11]
     b38: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
     b40: 00 84 5f c7 85 b9 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[230:233].reuse, vreg[142:145], vreg[126:133]
     b48: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
     b50: 00 84 5d cb 85 b9 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[230:233].reuse, vreg[150:153], vreg[118:125]
     b58: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
     b60: 00 84 5b cd 85 b9 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[230:233].reuse, vreg[154:157], vreg[110:117]
     b68: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     b70: 00 84 59 cf 84 b9 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[230:233], vreg[158:161], vreg[102:109]
     b78: 00 84 57 c7 85 ba d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[234:237].reuse, vreg[142:145], vreg[94:101]
     b80: 00 04 53 cb 85 3a d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[234:237].reuse, vreg[150:153], vreg[76:83]
     b88: 00 04 4b cd 85 3a cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[234:237].reuse, vreg[154:157], vreg[44:51]
     b90: 00 04 43 cf 84 3a c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[234:237], vreg[158:161], vreg[12:19]
     b98: 00 04 55 c7 85 21 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[134:137].reuse, vreg[142:145], vreg[84:91]
     ba0: 00 04 51 cb 85 21 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[134:137].reuse, vreg[150:153], vreg[68:75]
     ba8: 00 04 4f cd 85 21 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[134:137].reuse, vreg[154:157], vreg[60:67]
     bb0: 00 04 4d cf 84 21 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[134:137], vreg[158:161], vreg[52:59]
     bb8: 00 04 49 c7 85 22 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[138:141].reuse, vreg[142:145], vreg[36:43]
     bc0: 00 04 47 cb 85 22 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[138:141].reuse, vreg[150:153], vreg[28:35]
     bc8: 00 04 45 cd 85 22 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[138:141].reuse, vreg[154:157], vreg[20:27]
     bd0: 00 04 41 cf 84 22 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[138:141], vreg[158:161], vreg[4:11]
     bd8: 36 ff 0f 10 20 80 00 09      	s.cbr.az	sreg2, 0xfff36 <BB0_1>
     be0: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     be8: 01 00 00 00 e0 81 80 28      	s.shll.b32	sreg2, sreg7, 0x1
     bf0: 00 00 00 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg2
     bf8: 00 00 00 00 00 40 f0 08      	s.wait	commit_group(0)
     c00: 00 00 00 00 00 00 00 08      	s.nop
     c08: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     c10: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     c18: 00 80 00 00 e0 80 40 20      	s.add.i32	sreg2, sreg3, 0x8000
     c20: 00 88 00 00 e0 40 41 20      	s.add.i32	sreg5, sreg3, 0x8800
     c28: 04 00 00 00 a0 00 01 28      	s.shrl.b32	sreg4, sreg2, 0x4
     c30: 01 00 10 00 20 80 00 18      	s.mov.b32	sreg2, 0x100001
     c38: 00 98 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x9800
     c40: 00 90 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x9000
     c48: 04 00 00 00 60 41 01 28      	s.shrl.b32	sreg5, sreg5, 0x4
     c50: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     c58: 40 00 00 04 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg4] @sreg2
     c60: 0d 00 00 00 21 57 97 a2      	v.shll.b32	vreg93, vreg92.reuse, 0xd
     c68: 40 00 00 05 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg5] @sreg2
     c70: 40 00 00 06 00 80 e3 ee      	tsm.ld.swzl.b32x4.trans0	vreg[142:145], [sreg6] @sreg2
     c78: 04 00 00 00 e0 01 01 28      	s.shrl.b32	sreg4, sreg7, 0x4
     c80: 40 00 00 04 00 80 e4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[146:149], [sreg4] @sreg2
     c88: 01 00 00 00 60 c2 81 28      	s.shll.b32	sreg7, sreg9, 0x1
     c90: 00 00 80 03 00 7e 41 20      	s.add.i32	sreg5, c0x0, sreg7
     c98: 00 80 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x18000
     ca0: 20 80 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x18020
     ca8: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     cb0: 40 00 04 07 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg7] @sreg2
     cb8: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     cc0: 40 00 04 06 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg6] @sreg2
     cc8: 40 80 01 00 60 01 41 20      	s.add.i32	sreg4, sreg5, 0x18040
     cd0: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     cd8: 40 00 04 04 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg4] @sreg2
     ce0: 60 80 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18060
     ce8: 04 00 00 00 20 c2 01 28      	s.shrl.b32	sreg7, sreg8, 0x4
     cf0: 40 00 04 07 01 80 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[162:165], [sreg7] @sreg2
     cf8: 20 80 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x8020
     d00: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     d08: 40 00 00 06 00 80 e9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[166:169], [sreg6] @sreg2
     d10: 20 88 00 00 e0 00 41 20      	s.add.i32	sreg4, sreg3, 0x8820
     d18: 20 98 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0x9820
     d20: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     d28: 40 00 00 04 00 80 ea ee      	tsm.ld.swzl.b32x4.trans0	vreg[170:173], [sreg4] @sreg2
     d30: 20 90 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x9020
     d38: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     d40: 40 00 00 07 00 80 ed ee      	tsm.ld.swzl.b32x4.trans0	vreg[182:185], [sreg7] @sreg2
     d48: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     d50: 00 84 57 cb 85 a2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[138:141].reuse, vreg[150:153], vreg[94:101]
     d58: 04 00 00 00 20 82 01 28      	s.shrl.b32	sreg6, sreg8, 0x4
     d60: 40 00 00 06 00 80 ef ee      	tsm.ld.swzl.b32x4.trans0	vreg[190:193], [sreg6] @sreg2
     d68: 00 88 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18800
     d70: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     d78: 00 04 53 cd 85 22 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[138:141].reuse, vreg[154:157], vreg[76:83]
     d80: 04 00 00 00 20 02 01 28      	s.shrl.b32	sreg4, sreg8, 0x4
     d88: 40 00 04 04 01 80 f0 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[194:197], [sreg4] @sreg2
     d90: 20 88 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18820
     d98: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     da0: 00 04 4b cf 85 22 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[138:141].reuse, vreg[158:161], vreg[44:51]
     da8: 04 00 00 00 20 c2 01 28      	s.shrl.b32	sreg7, sreg8, 0x4
     db0: 40 00 04 07 01 80 f1 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[198:201], [sreg7] @sreg2
     db8: 40 88 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18840
     dc0: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     dc8: 00 04 43 d1 84 22 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[138:141], vreg[162:165], vreg[12:19]
     dd0: 04 00 00 00 20 82 01 28      	s.shrl.b32	sreg6, sreg8, 0x4
     dd8: 40 00 04 06 01 80 f2 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[202:205], [sreg6] @sreg2
     de0: 60 88 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18860
     de8: 00 84 5f cb 85 a1 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[134:137].reuse, vreg[150:153], vreg[126:133]
     df0: 04 00 00 00 20 02 01 28      	s.shrl.b32	sreg4, sreg8, 0x4
     df8: 40 00 04 04 01 80 f3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[206:209], [sreg4] @sreg2
     e00: 40 90 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x9040
     e08: 00 84 5d cd 85 a1 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[134:137].reuse, vreg[154:157], vreg[118:125]
     e10: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     e18: 40 88 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x8840
     e20: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     e28: 00 84 5b cf 85 a1 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[134:137].reuse, vreg[158:161], vreg[110:117]
     e30: 40 80 00 00 e0 00 41 20      	s.add.i32	sreg4, sreg3, 0x8040
     e38: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     e40: 40 00 00 04 00 80 f4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[210:213], [sreg4] @sreg2
     e48: 00 84 59 d1 84 a1 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[134:137], vreg[162:165], vreg[102:109]
     e50: 40 00 00 06 00 80 ee ee      	tsm.ld.swzl.b32x4.trans0	vreg[186:189], [sreg6] @sreg2
     e58: 40 00 00 07 00 80 ec ee      	tsm.ld.swzl.b32x4.trans0	vreg[178:181], [sreg7] @sreg2
     e60: 00 04 55 cb 85 23 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[142:145].reuse, vreg[150:153], vreg[84:91]
     e68: 40 98 00 00 e0 00 41 20      	s.add.i32	sreg4, sreg3, 0x9840
     e70: 00 04 51 cd 85 23 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[142:145].reuse, vreg[154:157], vreg[68:75]
     e78: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     e80: 40 00 00 04 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg4] @sreg2
     e88: 00 90 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x19000
     e90: 00 04 4f cf 85 23 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[142:145].reuse, vreg[158:161], vreg[60:67]
     e98: 20 90 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x19020
     ea0: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     ea8: 40 00 04 06 01 80 eb ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[174:177], [sreg6] @sreg2
     eb0: 00 04 4d d1 84 23 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[142:145], vreg[162:165], vreg[52:59]
     eb8: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     ec0: 40 90 01 00 60 01 41 20      	s.add.i32	sreg4, sreg5, 0x19040
     ec8: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     ed0: 00 04 49 cb 84 24 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[146:149], vreg[150:153], vreg[36:43]
     ed8: 60 90 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x19060
     ee0: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     ee8: 00 84 57 e1 85 aa d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[170:173].reuse, vreg[194:197], vreg[94:101]
     ef0: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     ef8: 07 00 00 00 00 40 c0 08      	s.wait	tsmcnt(7)
     f00: 00 04 53 e3 85 2a d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[170:173].reuse, vreg[198:201], vreg[76:83]
     f08: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     f10: 00 04 4b e5 85 2a cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[170:173].reuse, vreg[202:205], vreg[44:51]
     f18: 05 00 00 00 00 40 c0 08      	s.wait	tsmcnt(5)
     f20: 00 04 43 e7 84 2a c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[170:173], vreg[206:209], vreg[12:19]
     f28: 00 04 55 e1 85 2d d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[182:185].reuse, vreg[194:197], vreg[84:91]
     f30: 40 00 04 07 01 80 ea ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[170:173], [sreg7] @sreg2
     f38: 00 04 51 e3 85 2d d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[182:185].reuse, vreg[198:201], vreg[68:75]
     f40: 40 00 04 04 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg4] @sreg2
     f48: 40 00 04 06 01 80 e3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[142:145], [sreg6] @sreg2
     f50: 00 04 4f e5 85 2d cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[182:185].reuse, vreg[202:205], vreg[60:67]
     f58: 60 80 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x8060
     f60: 00 04 4d e7 84 2d cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[182:185], vreg[206:209], vreg[52:59]
     f68: 60 88 00 00 e0 00 41 20      	s.add.i32	sreg4, sreg3, 0x8860
     f70: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     f78: 40 00 00 07 00 80 f5 ee      	tsm.ld.swzl.b32x4.trans0	vreg[214:217], [sreg7] @sreg2
     f80: 00 04 41 d1 84 24 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[146:149], vreg[162:165], vreg[4:11]
     f88: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     f90: 60 90 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x9060
     f98: 60 98 00 00 e0 c0 40 20      	s.add.i32	sreg3, sreg3, 0x9860
     fa0: 40 00 00 04 00 80 ed ee      	tsm.ld.swzl.b32x4.trans0	vreg[182:185], [sreg4] @sreg2
     fa8: 00 84 5f e1 85 a9 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[166:169].reuse, vreg[194:197], vreg[126:133]
     fb0: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     fb8: 04 00 00 00 e0 c0 00 28      	s.shrl.b32	sreg3, sreg3, 0x4
     fc0: 00 84 5d e3 85 a9 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[166:169].reuse, vreg[198:201], vreg[118:125]
     fc8: 00 98 01 00 60 01 41 20      	s.add.i32	sreg4, sreg5, 0x19800
     fd0: 00 84 5b e5 85 a9 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[166:169].reuse, vreg[202:205], vreg[110:117]
     fd8: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
     fe0: 00 84 59 e7 84 a9 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[166:169], vreg[206:209], vreg[102:109]
     fe8: 00 04 45 cf 85 24 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[146:149].reuse, vreg[158:161], vreg[20:27]
     ff0: 40 00 00 06 00 80 e9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[166:169], [sreg6] @sreg2
     ff8: 00 04 47 cd 84 24 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[146:149], vreg[154:157], vreg[28:35]
    1000: 40 00 00 03 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg3] @sreg2
    1008: 40 00 04 04 01 80 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[162:165], [sreg4] @sreg2
    1010: 00 04 49 e1 85 2f c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[190:193].reuse, vreg[194:197], vreg[36:43]
    1018: 20 98 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x19820
    1020: 00 04 47 e3 85 2f c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[190:193].reuse, vreg[198:201], vreg[28:35]
    1028: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
    1030: 40 00 04 06 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg6] @sreg2
    1038: 40 98 01 00 60 c1 40 20      	s.add.i32	sreg3, sreg5, 0x19840
    1040: 00 04 45 e5 85 2f c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[190:193].reuse, vreg[202:205], vreg[20:27]
    1048: 04 00 00 00 e0 c0 00 28      	s.shrl.b32	sreg3, sreg3, 0x4
    1050: 40 00 04 03 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg3] @sreg2
    1058: 60 98 01 00 60 01 41 20      	s.add.i32	sreg4, sreg5, 0x19860
    1060: 00 04 41 e7 84 2f c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[190:193], vreg[206:209], vreg[4:11]
    1068: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
    1070: 40 00 04 04 01 80 e4 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[146:149], [sreg4] @sreg2
    1078: 14 00 00 00 e0 49 81 28      	s.shll.b32	sreg5, sreg39, 0x14
    1080: 0b 00 00 00 00 40 c0 08      	s.wait	tsmcnt(11)
    1088: 00 84 5f d7 85 b4 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[210:213].reuse, vreg[174:177], vreg[126:133]
    1090: 08 00 00 00 a0 c9 80 28      	s.shll.b32	sreg3, sreg38, 0x8
    1098: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
    10a0: 00 84 5d d5 85 b4 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[210:213].reuse, vreg[170:173], vreg[118:125]
    10a8: 0a 00 00 00 20 97 af a2      	v.shll.b32	vreg190, vreg92, 0xa
    10b0: 00 00 0c 00 20 80 00 18      	s.mov.b32	sreg2, 0xc0000
    10b8: 00 70 00 00 a0 af 2f 9a      	v.and.b32	vreg190, vreg190, 0x7000
    10c0: 09 00 00 00 00 40 c0 08      	s.wait	tsmcnt(9)
    10c8: 00 84 5b cb 84 b4 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[210:213], vreg[150:153], vreg[110:117]
    10d0: 80 ba ef 2e 80 40 57 67      	v.lop3.b32	vreg93, sreg2, vreg93, vreg190 # 0xea
    10d8: 01 00 00 00 20 d7 2f a2      	v.shrl.b32	vreg191, vreg92, 0x1
    10e0: 00 c0 80 2e 40 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg93, sreg3
    10e8: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    10f0: 00 84 5f d1 84 b5 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[214:217], vreg[162:165], vreg[126:133]
    10f8: c0 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0xc0
    1100: 80 7a d7 5f 80 40 57 67      	v.lop3.b32	vreg93, sreg2, vreg191, vreg93 # 0xea
    1108: 01 00 00 00 20 17 97 a2      	v.shll.b32	vreg92, vreg92, 0x1
    1110: 00 84 59 c7 84 b4 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[210:213], vreg[142:145], vreg[102:109]
    1118: 06 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0x6
    1120: 80 7a 57 2e 80 00 57 67      	v.lop3.b32	vreg92, sreg2, vreg92, vreg93 # 0xea
    1128: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    1130: 00 84 5d cf 84 b5 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[214:217], vreg[158:161], vreg[118:125]
    1138: 00 40 01 2e 40 3e 57 64      	v.madl.i32	vreg92, c0x1, vreg92, sreg5
    1140: 00 80 00 00 20 80 0e 18      	s.mov.b32	sreg58, 0x8000
    1148: 00 80 0e 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg58
    1150: 00 84 57 d7 84 ae d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[186:189], vreg[174:177], vreg[94:101]
    1158: 48 01 01 00 24 97 df cc      	vmem.st.b32x2.sign	vreg[126:127], [0x0 + vreg92 * 0x4] @sreg[10:11]
    1160: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1168: 00 84 5b cd 85 b5 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[214:217].reuse, vreg[154:157], vreg[110:117]
    1170: 48 01 01 00 64 17 e0 cc      	vmem.st.b32x2.sign	vreg[128:129], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1178: 48 01 01 02 24 97 e0 cc      	vmem.st.b32x2.sign	vreg[130:131], [0x20 + vreg92 * 0x4] @sreg[10:11]
    1180: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1188: 00 84 59 c9 84 b5 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[214:217], vreg[146:149], vreg[102:109]
    1190: 00 04 53 d5 84 2e d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[186:189], vreg[170:173], vreg[76:83]
    1198: 00 84 57 d1 84 ad d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[182:185], vreg[162:165], vreg[94:101]
    11a0: 00 04 4b cb 84 2e cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[186:189], vreg[150:153], vreg[44:51]
    11a8: 08 80 00 00 20 c0 0e 18      	s.mov.b32	sreg59, 0x8008
    11b0: 00 c0 0e 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg59
    11b8: 00 04 53 cf 84 2d d3 70      	v.mma.f32.bf16.m16n16k16	vreg[76:83], vreg[182:185], vreg[158:161], vreg[76:83]
    11c0: 48 01 01 00 64 17 e1 cc      	vmem.st.b32x2.sign	vreg[132:133], [0x0 + vreg93 * 0x4] @sreg[10:11]
    11c8: 00 04 43 c7 84 2e c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[186:189], vreg[142:145], vreg[12:19]
    11d0: 48 01 01 04 24 97 dd cc      	vmem.st.b32x2.sign	vreg[118:119], [0x40 + vreg92 * 0x4] @sreg[10:11]
    11d8: 00 04 4b cd 84 2d cb 70      	v.mma.f32.bf16.m16n16k16	vreg[44:51], vreg[182:185], vreg[154:157], vreg[44:51]
    11e0: 00 04 55 d7 84 2c d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[178:181], vreg[174:177], vreg[84:91]
    11e8: 00 04 43 c9 84 2d c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[182:185], vreg[146:149], vreg[12:19]
    11f0: 10 80 00 00 20 00 0f 18      	s.mov.b32	sreg60, 0x8010
    11f8: 00 00 0f 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg60
    1200: 00 04 51 d5 84 2c d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[178:181], vreg[170:173], vreg[68:75]
    1208: 48 01 01 00 64 17 de cc      	vmem.st.b32x2.sign	vreg[120:121], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1210: 00 04 55 d1 84 29 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[84:91], vreg[166:169], vreg[162:165], vreg[84:91]
    1218: 48 01 01 06 24 97 de cc      	vmem.st.b32x2.sign	vreg[122:123], [0x60 + vreg92 * 0x4] @sreg[10:11]
    1220: 00 04 4f cb 84 2c cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[178:181], vreg[150:153], vreg[60:67]
    1228: 00 04 51 cf 84 29 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[68:75], vreg[166:169], vreg[158:161], vreg[68:75]
    1230: 00 04 4d c7 84 2c cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[178:181], vreg[142:145], vreg[52:59]
    1238: 18 80 00 00 20 40 0f 18      	s.mov.b32	sreg61, 0x8018
    1240: 00 40 0f 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg61
    1248: 00 04 4f cd 84 29 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[60:67], vreg[166:169], vreg[154:157], vreg[60:67]
    1250: 48 01 01 00 64 17 df cc      	vmem.st.b32x2.sign	vreg[124:125], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1258: 00 04 49 d7 84 21 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[134:137], vreg[174:177], vreg[36:43]
    1260: 48 01 01 08 24 97 db cc      	vmem.st.b32x2.sign	vreg[110:111], [0x80 + vreg92 * 0x4] @sreg[10:11]
    1268: 00 04 4d c9 84 29 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[52:59], vreg[166:169], vreg[146:149], vreg[52:59]
    1270: 00 04 47 d5 84 21 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[134:137], vreg[170:173], vreg[28:35]
    1278: 00 04 49 d1 84 22 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[138:141], vreg[162:165], vreg[36:43]
    1280: 20 80 00 00 20 80 0f 18      	s.mov.b32	sreg62, 0x8020
    1288: 00 80 0f 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg62
    1290: 00 04 45 cb 84 21 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[134:137], vreg[150:153], vreg[20:27]
    1298: 48 01 01 00 64 17 dc cc      	vmem.st.b32x2.sign	vreg[112:113], [0x0 + vreg93 * 0x4] @sreg[10:11]
    12a0: 00 04 47 cf 84 22 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[138:141], vreg[158:161], vreg[28:35]
    12a8: 48 01 01 0a 24 97 dc cc      	vmem.st.b32x2.sign	vreg[114:115], [0xa0 + vreg92 * 0x4] @sreg[10:11]
    12b0: 00 04 41 c7 84 21 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[134:137], vreg[142:145], vreg[4:11]
    12b8: 00 04 45 cd 85 22 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[138:141].reuse, vreg[154:157], vreg[20:27]
    12c0: 00 04 41 c9 84 22 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[138:141], vreg[146:149], vreg[4:11]
    12c8: 28 80 00 00 20 c0 0f 18      	s.mov.b32	sreg63, 0x8028
    12d0: 00 c0 0f 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg63
    12d8: 48 01 01 00 64 17 dd cc      	vmem.st.b32x2.sign	vreg[116:117], [0x0 + vreg93 * 0x4] @sreg[10:11]
    12e0: 48 01 01 0c 24 97 d9 cc      	vmem.st.b32x2.sign	vreg[102:103], [0xc0 + vreg92 * 0x4] @sreg[10:11]
    12e8: 30 80 00 00 20 00 12 18      	s.mov.b32	sreg72, 0x8030
    12f0: 00 00 12 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg72
    12f8: 48 01 01 00 64 17 da cc      	vmem.st.b32x2.sign	vreg[104:105], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1300: 48 01 01 0e 24 97 da cc      	vmem.st.b32x2.sign	vreg[106:107], [0xe0 + vreg92 * 0x4] @sreg[10:11]
    1308: 38 80 00 00 20 40 12 18      	s.mov.b32	sreg73, 0x8038
    1310: 00 40 12 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg73
    1318: 48 01 01 00 64 17 db cc      	vmem.st.b32x2.sign	vreg[108:109], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1320: 00 00 01 00 20 80 12 18      	s.mov.b32	sreg74, 0x10000
    1328: 00 80 12 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg74
    1330: 48 01 01 00 64 97 d7 cc      	vmem.st.b32x2.sign	vreg[94:95], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1338: 00 80 01 00 20 c0 12 18      	s.mov.b32	sreg75, 0x18000
    1340: 00 c0 12 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg75
    1348: 48 01 01 00 64 17 d8 cc      	vmem.st.b32x2.sign	vreg[96:97], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1350: 08 00 01 00 20 00 13 18      	s.mov.b32	sreg76, 0x10008
    1358: 00 00 13 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg76
    1360: 48 01 01 00 64 97 d8 cc      	vmem.st.b32x2.sign	vreg[98:99], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1368: 08 80 01 00 20 40 13 18      	s.mov.b32	sreg77, 0x18008
    1370: 00 40 13 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg77
    1378: 48 01 01 00 64 17 d9 cc      	vmem.st.b32x2.sign	vreg[100:101], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1380: 10 00 01 00 20 80 13 18      	s.mov.b32	sreg78, 0x10010
    1388: 00 80 13 2e 42 7e 57 64      	v.madl.i32	vreg93, c0x1, vreg92.reuse, sreg78
    1390: 48 01 01 00 64 17 d3 cc      	vmem.st.b32x2.sign	vreg[76:77], [0x0 + vreg93 * 0x4] @sreg[10:11]
    1398: 10 80 01 00 20 c0 13 18      	s.mov.b32	sreg79, 0x18010
    13a0: 00 c0 13 2e 42 3e 53 64      	v.madl.i32	vreg76, c0x1, vreg92.reuse, sreg79
    13a8: 48 01 01 00 24 93 d3 cc      	vmem.st.b32x2.sign	vreg[78:79], [0x0 + vreg76 * 0x4] @sreg[10:11]
    13b0: 18 00 01 00 20 00 16 18      	s.mov.b32	sreg88, 0x10018
    13b8: 00 00 16 2e 42 3e 53 64      	v.madl.i32	vreg76, c0x1, vreg92.reuse, sreg88
    13c0: 48 01 01 00 24 13 d4 cc      	vmem.st.b32x2.sign	vreg[80:81], [0x0 + vreg76 * 0x4] @sreg[10:11]
    13c8: 18 80 01 00 20 40 16 18      	s.mov.b32	sreg89, 0x18018
    13d0: 00 40 16 2e 42 3e 53 64      	v.madl.i32	vreg76, c0x1, vreg92.reuse, sreg89
    13d8: 48 01 01 00 24 93 d4 cc      	vmem.st.b32x2.sign	vreg[82:83], [0x0 + vreg76 * 0x4] @sreg[10:11]
    13e0: 20 00 01 00 20 80 16 18      	s.mov.b32	sreg90, 0x10020
    13e8: 00 80 16 2e 42 3e 53 64      	v.madl.i32	vreg76, c0x1, vreg92.reuse, sreg90
    13f0: 48 01 01 00 24 13 cb cc      	vmem.st.b32x2.sign	vreg[44:45], [0x0 + vreg76 * 0x4] @sreg[10:11]
    13f8: 20 80 01 00 20 c0 16 18      	s.mov.b32	sreg91, 0x18020
    1400: 00 c0 16 2e 42 3e 4b 64      	v.madl.i32	vreg44, c0x1, vreg92.reuse, sreg91
    1408: 48 01 01 00 24 8b cb cc      	vmem.st.b32x2.sign	vreg[46:47], [0x0 + vreg44 * 0x4] @sreg[10:11]
    1410: 28 00 01 00 20 00 17 18      	s.mov.b32	sreg92, 0x10028
    1418: 00 00 17 2e 42 3e 4b 64      	v.madl.i32	vreg44, c0x1, vreg92.reuse, sreg92
    1420: 48 01 01 00 24 0b cc cc      	vmem.st.b32x2.sign	vreg[48:49], [0x0 + vreg44 * 0x4] @sreg[10:11]
    1428: 28 80 01 00 20 40 17 18      	s.mov.b32	sreg93, 0x18028
    1430: 00 40 17 2e 42 3e 4b 64      	v.madl.i32	vreg44, c0x1, vreg92.reuse, sreg93
    1438: 48 01 01 00 24 8b cc cc      	vmem.st.b32x2.sign	vreg[50:51], [0x0 + vreg44 * 0x4] @sreg[10:11]
    1440: 30 00 01 00 20 80 17 18      	s.mov.b32	sreg94, 0x10030
    1448: 00 80 17 2e 42 3e 4b 64      	v.madl.i32	vreg44, c0x1, vreg92.reuse, sreg94
    1450: 48 01 01 00 24 0b c3 cc      	vmem.st.b32x2.sign	vreg[12:13], [0x0 + vreg44 * 0x4] @sreg[10:11]
    1458: 30 80 01 00 20 c0 17 18      	s.mov.b32	sreg95, 0x18030
    1460: 00 c0 17 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg95
    1468: 48 01 01 00 24 83 c3 cc      	vmem.st.b32x2.sign	vreg[14:15], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1470: 38 00 01 00 20 00 1a 18      	s.mov.b32	sreg104, 0x10038
    1478: 00 00 1a 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg104
    1480: 48 01 01 00 24 03 c4 cc      	vmem.st.b32x2.sign	vreg[16:17], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1488: 38 80 01 00 20 40 1a 18      	s.mov.b32	sreg105, 0x18038
    1490: 00 40 1a 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg105
    1498: 48 01 01 00 24 83 c4 cc      	vmem.st.b32x2.sign	vreg[18:19], [0x0 + vreg12 * 0x4] @sreg[10:11]
    14a0: 00 00 02 00 20 80 1a 18      	s.mov.b32	sreg106, 0x20000
    14a8: 00 80 1a 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg106
    14b0: 48 01 01 00 24 03 d5 cc      	vmem.st.b32x2.sign	vreg[84:85], [0x0 + vreg12 * 0x4] @sreg[10:11]
    14b8: 00 80 02 00 20 c0 1a 18      	s.mov.b32	sreg107, 0x28000
    14c0: 00 c0 1a 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg107
    14c8: 48 01 01 00 24 83 d5 cc      	vmem.st.b32x2.sign	vreg[86:87], [0x0 + vreg12 * 0x4] @sreg[10:11]
    14d0: 08 00 02 00 20 00 1b 18      	s.mov.b32	sreg108, 0x20008
    14d8: 00 00 1b 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg108
    14e0: 48 01 01 00 24 03 d6 cc      	vmem.st.b32x2.sign	vreg[88:89], [0x0 + vreg12 * 0x4] @sreg[10:11]
    14e8: 08 80 02 00 20 40 1b 18      	s.mov.b32	sreg109, 0x28008
    14f0: 00 40 1b 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg109
    14f8: 48 01 01 00 24 83 d6 cc      	vmem.st.b32x2.sign	vreg[90:91], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1500: 10 00 02 00 20 80 1b 18      	s.mov.b32	sreg110, 0x20010
    1508: 00 80 1b 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg110
    1510: 48 01 01 00 24 03 d1 cc      	vmem.st.b32x2.sign	vreg[68:69], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1518: 10 80 02 00 20 c0 1b 18      	s.mov.b32	sreg111, 0x28010
    1520: 00 c0 1b 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg111
    1528: 48 01 01 00 24 83 d1 cc      	vmem.st.b32x2.sign	vreg[70:71], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1530: 18 00 02 00 20 00 1e 18      	s.mov.b32	sreg120, 0x20018
    1538: 00 00 1e 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg120
    1540: 48 01 01 00 24 03 d2 cc      	vmem.st.b32x2.sign	vreg[72:73], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1548: 18 80 02 00 20 40 1e 18      	s.mov.b32	sreg121, 0x28018
    1550: 00 40 1e 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg121
    1558: 48 01 01 00 24 83 d2 cc      	vmem.st.b32x2.sign	vreg[74:75], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1560: 20 00 02 00 20 80 1e 18      	s.mov.b32	sreg122, 0x20020
    1568: 00 80 1e 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg122
    1570: 48 01 01 00 24 03 cf cc      	vmem.st.b32x2.sign	vreg[60:61], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1578: 20 80 02 00 20 c0 1e 18      	s.mov.b32	sreg123, 0x28020
    1580: 00 c0 1e 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg123
    1588: 48 01 01 00 24 83 cf cc      	vmem.st.b32x2.sign	vreg[62:63], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1590: 28 00 02 00 20 00 1f 18      	s.mov.b32	sreg124, 0x20028
    1598: 00 00 1f 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg124
    15a0: 48 01 01 00 24 03 d0 cc      	vmem.st.b32x2.sign	vreg[64:65], [0x0 + vreg12 * 0x4] @sreg[10:11]
    15a8: 28 80 02 00 20 40 1f 18      	s.mov.b32	sreg125, 0x28028
    15b0: 00 40 1f 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg125
    15b8: 48 01 01 00 24 83 d0 cc      	vmem.st.b32x2.sign	vreg[66:67], [0x0 + vreg12 * 0x4] @sreg[10:11]
    15c0: 30 00 02 00 20 80 1f 18      	s.mov.b32	sreg126, 0x20030
    15c8: 00 80 1f 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg126
    15d0: 48 01 01 00 24 03 cd cc      	vmem.st.b32x2.sign	vreg[52:53], [0x0 + vreg12 * 0x4] @sreg[10:11]
    15d8: 30 80 02 00 20 c0 1f 18      	s.mov.b32	sreg127, 0x28030
    15e0: 00 c0 1f 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg127
    15e8: 48 01 01 00 24 83 cd cc      	vmem.st.b32x2.sign	vreg[54:55], [0x0 + vreg12 * 0x4] @sreg[10:11]
    15f0: 38 00 02 00 20 00 22 18      	s.mov.b32	sreg136, 0x20038
    15f8: 00 00 22 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg136
    1600: 48 01 01 00 24 03 ce cc      	vmem.st.b32x2.sign	vreg[56:57], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1608: 38 80 02 00 20 40 22 18      	s.mov.b32	sreg137, 0x28038
    1610: 00 40 22 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg137
    1618: 48 01 01 00 24 83 ce cc      	vmem.st.b32x2.sign	vreg[58:59], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1620: 00 00 03 00 20 80 22 18      	s.mov.b32	sreg138, 0x30000
    1628: 00 80 22 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg138
    1630: 48 01 01 00 24 03 c9 cc      	vmem.st.b32x2.sign	vreg[36:37], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1638: 00 80 03 00 20 c0 22 18      	s.mov.b32	sreg139, 0x38000
    1640: 00 c0 22 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg139
    1648: 48 01 01 00 24 83 c9 cc      	vmem.st.b32x2.sign	vreg[38:39], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1650: 08 00 03 00 20 00 23 18      	s.mov.b32	sreg140, 0x30008
    1658: 00 00 23 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg140
    1660: 48 01 01 00 24 03 ca cc      	vmem.st.b32x2.sign	vreg[40:41], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1668: 08 80 03 00 20 40 23 18      	s.mov.b32	sreg141, 0x38008
    1670: 00 40 23 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg141
    1678: 48 01 01 00 24 83 ca cc      	vmem.st.b32x2.sign	vreg[42:43], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1680: 10 00 03 00 20 80 23 18      	s.mov.b32	sreg142, 0x30010
    1688: 00 80 23 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg142
    1690: 48 01 01 00 24 03 c7 cc      	vmem.st.b32x2.sign	vreg[28:29], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1698: 10 80 03 00 20 c0 23 18      	s.mov.b32	sreg143, 0x38010
    16a0: 00 c0 23 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg143
    16a8: 48 01 01 00 24 83 c7 cc      	vmem.st.b32x2.sign	vreg[30:31], [0x0 + vreg12 * 0x4] @sreg[10:11]
    16b0: 18 00 03 00 20 00 26 18      	s.mov.b32	sreg152, 0x30018
    16b8: 00 00 26 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg152
    16c0: 48 01 01 00 24 03 c8 cc      	vmem.st.b32x2.sign	vreg[32:33], [0x0 + vreg12 * 0x4] @sreg[10:11]
    16c8: 18 80 03 00 20 40 26 18      	s.mov.b32	sreg153, 0x38018
    16d0: 00 40 26 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg153
    16d8: 48 01 01 00 24 83 c8 cc      	vmem.st.b32x2.sign	vreg[34:35], [0x0 + vreg12 * 0x4] @sreg[10:11]
    16e0: 20 00 03 00 20 80 26 18      	s.mov.b32	sreg154, 0x30020
    16e8: 00 80 26 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg154
    16f0: 48 01 01 00 24 03 c5 cc      	vmem.st.b32x2.sign	vreg[20:21], [0x0 + vreg12 * 0x4] @sreg[10:11]
    16f8: 20 80 03 00 20 c0 26 18      	s.mov.b32	sreg155, 0x38020
    1700: 00 c0 26 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg155
    1708: 48 01 01 00 24 83 c5 cc      	vmem.st.b32x2.sign	vreg[22:23], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1710: 28 00 03 00 20 00 27 18      	s.mov.b32	sreg156, 0x30028
    1718: 00 00 27 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg156
    1720: 48 01 01 00 24 03 c6 cc      	vmem.st.b32x2.sign	vreg[24:25], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1728: 28 80 03 00 20 40 27 18      	s.mov.b32	sreg157, 0x38028
    1730: 00 40 27 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg157
    1738: 48 01 01 00 24 83 c6 cc      	vmem.st.b32x2.sign	vreg[26:27], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1740: 30 00 03 00 20 80 27 18      	s.mov.b32	sreg158, 0x30030
    1748: 00 80 27 2e 42 3e 43 64      	v.madl.i32	vreg12, c0x1, vreg92.reuse, sreg158
    1750: 48 01 01 00 24 03 c1 cc      	vmem.st.b32x2.sign	vreg[4:5], [0x0 + vreg12 * 0x4] @sreg[10:11]
    1758: 30 80 03 00 20 c0 27 18      	s.mov.b32	sreg159, 0x38030
    1760: 00 c0 27 2e 42 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg92.reuse, sreg159
    1768: 48 01 01 00 24 81 c1 cc      	vmem.st.b32x2.sign	vreg[6:7], [0x0 + vreg4 * 0x4] @sreg[10:11]
    1770: 38 00 03 00 20 00 2a 18      	s.mov.b32	sreg168, 0x30038
    1778: 00 00 2a 2e 42 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg92.reuse, sreg168
    1780: 48 01 01 00 24 01 c2 cc      	vmem.st.b32x2.sign	vreg[8:9], [0x0 + vreg4 * 0x4] @sreg[10:11]
    1788: 38 80 03 00 20 40 2a 18      	s.mov.b32	sreg169, 0x38038
    1790: 00 40 2a 2e 40 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg92, sreg169
    1798: 48 01 01 00 24 81 c2 cc      	vmem.st.b32x2.sign	vreg[10:11], [0x0 + vreg4 * 0x4] @sreg[10:11]
    17a0: 00 00 00 00 00 00 80 7f      	simt.exit

00000000000017a8 <BB0_3>:
    17a8: 00 00 00 00 00 00 00 08      	s.nop
    17b0: fe ff 0f 30 20 00 00 09      	s.cbr	0xffffe <BB0_3>
    17b8: 00 00 00 00 00 00 00 08      	s.nop
    17c0: 00 00 00 00 00 00 00 08      	s.nop
    17c8: 00 00 00 00 00 00 00 08      	s.nop
    17d0: 00 00 00 00 00 00 00 08      	s.nop
    17d8: 00 00 00 00 00 00 00 08      	s.nop
    17e0: 00 00 00 00 00 00 00 08      	s.nop
    17e8: 00 00 00 00 00 00 00 08      	s.nop
    17f0: 00 00 00 00 00 00 00 08      	s.nop
    17f8: 00 00 00 00 00 00 00 08      	s.nop
    1800: 00 00 00 00 00 00 00 08      	s.nop
    1808: 00 00 00 00 00 00 00 08      	s.nop
    1810: 00 00 00 00 00 00 00 08      	s.nop
    1818: 00 00 00 00 00 00 00 08      	s.nop
    1820: 00 00 00 00 00 00 00 08      	s.nop
    1828: 00 00 00 00 00 00 00 08      	s.nop
    1830: 00 00 00 00 00 00 00 08      	s.nop
    1838: 00 00 00 00 00 00 00 08      	s.nop
    1840: 00 00 00 00 00 00 00 08      	s.nop
    1848: 00 00 00 00 00 00 00 08      	s.nop
