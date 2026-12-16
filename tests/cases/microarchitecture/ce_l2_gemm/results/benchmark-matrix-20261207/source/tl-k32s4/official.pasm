kernel.hgbin:	file format ELF64-ppu

ELF FILE 1:


Disassembly of section .text.kernel.kernel_kernel:

0000000000000000 <kernel_kernel>:
       0: 00 00 00 00 20 40 80 56      	v.mov.alllane.b32	vreg1, 0x0
       8: 00 00 00 00 20 80 80 56      	v.mov.alllane.b32	vreg2, 0x0
      10: 00 00 00 00 20 c0 00 50      	v.mov.b32	vreg3, 0x0
      18: 00 00 00 00 00 09 c1 57      	v.tid.init	vreg4, sreg[36:37]
      20: 00 00 00 00 80 01 05 1a      	s.mov.b64	sreg[20:21], sreg[6:7]
      28: ff 0f 00 00 20 01 0b 9a      	v.and.b32	vreg44, vreg4, 0xfff
      30: 08 00 00 00 e0 89 81 28      	s.shll.b32	sreg6, sreg39, 0x8
      38: 20 00 00 00 20 8b 40 b8      	v.mov.v2s	sreg2, vreg44, 0x20
      40: 00 00 00 00 20 40 01 18      	s.mov.b32	sreg5, 0x0
      48: ff ff 01 00 60 45 05 26      	s.and.b32	sreg21, sreg21, 0x1ffff
      50: 00 20 00 00 20 c0 06 18      	s.mov.b32	sreg27, 0x2000
      58: 00 00 3f 00 20 80 06 18      	s.mov.b32	sreg26, 0x3f0000
      60: 05 00 00 00 a0 00 41 28      	s.shra.i32	sreg4, sreg2, 0x5
      68: 0a 00 00 00 20 c1 80 28      	s.shll.b32	sreg3, sreg4, 0xa
      70: 00 00 80 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg3
      78: 04 00 00 00 20 01 81 28      	s.shll.b32	sreg4, sreg4, 0x4
      80: 00 00 00 02 80 81 45 20      	s.add.i32	sreg22, sreg6, sreg4
      88: ff 1f 00 00 20 40 06 18      	s.mov.b32	sreg25, 0x1fff
      90: ff 0f 00 80 20 c0 05 18      	s.mov.b32	sreg23, 0x80000fff
      98: 00 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x0
      a0: 00 00 00 00 c0 80 3c 18      	s.mov.b32	x0, sreg3
      a8: 00 00 00 02 20 80 01 18      	s.mov.b32	sreg6, 0x2000000
      b0: 0f 00 00 00 20 00 01 18      	s.mov.b32	sreg4, 0xf
      b8: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
      c0: 00 00 00 00 00 02 03 1a      	s.mov.b64	sreg[12:13], sreg[8:9]
      c8: 09 00 00 00 a0 89 83 28      	s.shll.b32	sreg14, sreg38, 0x9
      d0: ff ff 01 00 60 43 03 26      	s.and.b32	sreg13, sreg13, 0x1ffff
      d8: 00 00 7f 00 20 80 04 18      	s.mov.b32	sreg18, 0x7f0000
      e0: ff 0f 00 00 20 c0 03 18      	s.mov.b32	sreg15, 0xfff
      e8: ff 1f 00 00 20 40 04 18      	s.mov.b32	sreg17, 0x1fff
      f0: 00 20 00 00 20 c0 04 18      	s.mov.b32	sreg19, 0x2000
      f8: 07 00 00 00 20 00 0f 18      	s.mov.b32	sreg60, 0x7
     100: 00 00 00 00 20 40 0f 18      	s.mov.b32	sreg61, 0x0
     108: 00 00 00 02 20 80 0f 18      	s.mov.b32	sreg62, 0x2000000
     110: 00 00 00 00 20 80 1d 50      	v.mov.b32	vreg118, 0x0
     118: 01 00 10 00 20 40 07 18      	s.mov.b32	sreg29, 0x100001
     120: 00 00 00 00 20 80 07 18      	s.mov.b32	sreg30, 0x0
     128: 00 00 00 00 20 c0 1d 50      	v.mov.b32	vreg119, 0x0
     130: 00 00 00 00 20 00 1e 50      	v.mov.b32	vreg120, 0x0
     138: 05 02 00 00 a0 40 02 2e      	s.bfe.b32	sreg9, sreg2, 0x205
     140: 07 00 00 00 a0 80 40 28      	s.shra.i32	sreg2, sreg2, 0x7
     148: 0b 00 00 00 60 c2 81 28      	s.shll.b32	sreg7, sreg9, 0xb
     150: 09 00 00 00 a0 00 82 28      	s.shll.b32	sreg8, sreg2, 0x9
     158: 00 00 00 04 c0 01 42 20      	s.add.i32	sreg8, sreg7, sreg8
     160: 01 00 00 00 20 02 82 28      	s.shll.b32	sreg8, sreg8, 0x1
     168: 00 00 00 04 00 3e 47 20      	s.add.i32	sreg28, c0x0, sreg8
     170: 00 00 01 00 20 07 42 20      	s.add.i32	sreg8, sreg28, 0x10000
     178: 07 00 00 00 60 42 82 28      	s.shll.b32	sreg9, sreg9, 0x7
     180: 00 00 00 07 40 02 44 26      	s.or.b32	sreg16, sreg9, sreg14
     188: 03 00 00 00 a0 80 83 28      	s.shll.b32	sreg14, sreg2, 0x3
     190: 00 00 00 00 00 82 3c 18      	s.mov.b32	x0, sreg8
     198: 81 01 02 3c 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[60:67]
     1a0: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     1a8: 00 40 00 00 e0 40 42 20      	s.add.i32	sreg9, sreg3, 0x4000
     1b0: 40 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x40
     1b8: 00 00 00 00 00 04 11 1a      	s.mov.b64	sreg[68:69], sreg[16:17]
     1c0: 00 00 00 00 80 84 11 1a      	s.mov.b64	sreg[70:71], sreg[18:19]
     1c8: 00 00 00 00 00 04 11 18      	s.mov.b32	sreg68, sreg16
     1d0: 00 00 00 00 00 04 13 1a      	s.mov.b64	sreg[76:77], sreg[16:17]
     1d8: 00 00 00 00 80 83 12 1a      	s.mov.b64	sreg[74:75], sreg[14:15]
     1e0: 00 00 00 00 80 84 13 1a      	s.mov.b64	sreg[78:79], sreg[18:19]
     1e8: 00 00 00 00 00 03 12 1a      	s.mov.b64	sreg[72:73], sreg[12:13]
     1f0: 00 00 00 00 00 04 13 18      	s.mov.b32	sreg76, sreg16
     1f8: 00 00 00 00 20 40 1e 50      	v.mov.b32	vreg121, 0x0
     200: 00 00 00 00 20 80 1e 50      	v.mov.b32	vreg122, 0x0
     208: 00 00 00 00 20 c0 1e 50      	v.mov.b32	vreg123, 0x0
     210: 00 00 00 00 20 00 1f 50      	v.mov.b32	vreg124, 0x0
     218: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     220: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
     228: 00 00 00 00 80 83 10 1a      	s.mov.b64	sreg[66:67], sreg[14:15]
     230: 00 00 00 00 00 03 10 1a      	s.mov.b64	sreg[64:65], sreg[12:13]
     238: 00 00 00 00 20 40 1f 50      	v.mov.b32	vreg125, 0x0
     240: 00 00 00 00 20 80 1f 50      	v.mov.b32	vreg126, 0x0
     248: 00 00 00 00 20 c0 1f 50      	v.mov.b32	vreg127, 0x0
     250: 00 00 00 00 20 00 20 50      	v.mov.b32	vreg128, 0x0
     258: 00 00 00 00 20 40 20 50      	v.mov.b32	vreg129, 0x0
     260: 00 00 00 00 20 80 20 50      	v.mov.b32	vreg130, 0x0
     268: 00 00 00 00 20 c0 20 50      	v.mov.b32	vreg131, 0x0
     270: 00 00 00 00 20 00 21 50      	v.mov.b32	vreg132, 0x0
     278: 00 00 00 00 20 40 21 50      	v.mov.b32	vreg133, 0x0
     280: 00 00 00 00 20 80 1b 50      	v.mov.b32	vreg110, 0x0
     288: 00 00 00 00 20 c0 1b 50      	v.mov.b32	vreg111, 0x0
     290: 00 00 00 00 20 00 1c 50      	v.mov.b32	vreg112, 0x0
     298: 00 00 00 00 20 40 1c 50      	v.mov.b32	vreg113, 0x0
     2a0: 00 40 01 00 20 47 42 20      	s.add.i32	sreg9, sreg28, 0x14000
     2a8: 20 00 00 00 a0 03 46 20      	s.add.i32	sreg24, sreg14, 0x20
     2b0: 00 00 00 00 00 86 10 18      	s.mov.b32	sreg66, sreg24
     2b8: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     2c0: 01 08 02 3c 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[64:71], sreg[60:67]
     2c8: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     2d0: 00 80 00 00 e0 40 42 20      	s.add.i32	sreg9, sreg3, 0x8000
     2d8: 80 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0x80
     2e0: 00 00 00 00 20 80 1c 50      	v.mov.b32	vreg114, 0x0
     2e8: 00 00 00 00 20 c0 1c 50      	v.mov.b32	vreg115, 0x0
     2f0: 00 00 00 00 20 00 1d 50      	v.mov.b32	vreg116, 0x0
     2f8: 00 00 00 00 20 40 1d 50      	v.mov.b32	vreg117, 0x0
     300: 00 00 00 00 20 80 19 50      	v.mov.b32	vreg102, 0x0
     308: 00 00 00 00 20 c0 19 50      	v.mov.b32	vreg103, 0x0
     310: 00 00 00 00 20 00 1a 50      	v.mov.b32	vreg104, 0x0
     318: 00 00 00 00 20 40 1a 50      	v.mov.b32	vreg105, 0x0
     320: 00 00 00 00 20 80 1a 50      	v.mov.b32	vreg106, 0x0
     328: 00 00 00 00 20 c0 1a 50      	v.mov.b32	vreg107, 0x0
     330: 00 00 00 00 20 00 1b 50      	v.mov.b32	vreg108, 0x0
     338: 00 00 00 00 20 40 1b 50      	v.mov.b32	vreg109, 0x0
     340: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     348: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
     350: 00 00 00 00 20 80 17 50      	v.mov.b32	vreg94, 0x0
     358: 00 00 00 00 20 c0 17 50      	v.mov.b32	vreg95, 0x0
     360: 00 00 00 00 20 00 18 50      	v.mov.b32	vreg96, 0x0
     368: 00 00 00 00 20 40 18 50      	v.mov.b32	vreg97, 0x0
     370: 00 00 00 00 20 80 18 50      	v.mov.b32	vreg98, 0x0
     378: 00 00 00 00 20 c0 18 50      	v.mov.b32	vreg99, 0x0
     380: 00 00 00 00 20 00 19 50      	v.mov.b32	vreg100, 0x0
     388: 00 00 00 00 20 40 19 50      	v.mov.b32	vreg101, 0x0
     390: 00 00 00 00 20 80 15 50      	v.mov.b32	vreg86, 0x0
     398: 00 00 00 00 20 c0 15 50      	v.mov.b32	vreg87, 0x0
     3a0: 00 00 00 00 20 00 16 50      	v.mov.b32	vreg88, 0x0
     3a8: 00 00 00 00 20 40 16 50      	v.mov.b32	vreg89, 0x0
     3b0: 00 00 00 00 20 80 16 50      	v.mov.b32	vreg90, 0x0
     3b8: 00 00 00 00 20 c0 16 50      	v.mov.b32	vreg91, 0x0
     3c0: 00 00 00 00 20 00 17 50      	v.mov.b32	vreg92, 0x0
     3c8: 00 80 01 00 20 47 42 20      	s.add.i32	sreg9, sreg28, 0x18000
     3d0: 40 00 00 00 a0 03 46 20      	s.add.i32	sreg24, sreg14, 0x40
     3d8: 00 00 00 00 00 86 12 18      	s.mov.b32	sreg74, sreg24
     3e0: 00 00 00 00 40 82 3c 18      	s.mov.b32	x0, sreg9
     3e8: 01 09 02 3c 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[72:79], sreg[60:67]
     3f0: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     3f8: 0b 00 00 00 a0 40 82 28      	s.shll.b32	sreg9, sreg2, 0xb
     400: 60 00 00 00 a0 83 43 20      	s.add.i32	sreg14, sreg14, 0x60
     408: c0 00 00 00 20 00 06 18      	s.mov.b32	sreg24, 0xc0
     410: 01 00 08 80 20 00 07 18      	s.mov.b32	sreg28, 0x80080001
     418: 00 00 00 00 20 40 17 50      	v.mov.b32	vreg93, 0x0
     420: 00 00 00 00 20 80 13 50      	v.mov.b32	vreg78, 0x0
     428: 00 00 00 00 20 c0 13 50      	v.mov.b32	vreg79, 0x0
     430: 00 00 00 00 20 00 14 50      	v.mov.b32	vreg80, 0x0
     438: 00 00 00 00 20 40 14 50      	v.mov.b32	vreg81, 0x0
     440: 00 00 00 00 20 80 14 50      	v.mov.b32	vreg82, 0x0
     448: 00 00 00 00 20 c0 14 50      	v.mov.b32	vreg83, 0x0
     450: 00 00 00 00 20 00 15 50      	v.mov.b32	vreg84, 0x0
     458: 00 00 00 00 20 40 15 50      	v.mov.b32	vreg85, 0x0
     460: 00 00 00 00 20 80 11 50      	v.mov.b32	vreg70, 0x0
     468: 00 00 00 00 20 c0 11 50      	v.mov.b32	vreg71, 0x0
     470: 00 00 00 00 20 00 12 50      	v.mov.b32	vreg72, 0x0
     478: 00 00 00 00 20 40 12 50      	v.mov.b32	vreg73, 0x0
     480: 00 00 00 00 20 80 12 50      	v.mov.b32	vreg74, 0x0
     488: 00 00 00 00 20 c0 12 50      	v.mov.b32	vreg75, 0x0
     490: 00 00 00 00 20 00 13 50      	v.mov.b32	vreg76, 0x0
     498: 00 00 00 00 20 40 13 50      	v.mov.b32	vreg77, 0x0
     4a0: 00 00 00 00 20 80 0f 50      	v.mov.b32	vreg62, 0x0
     4a8: 00 00 00 00 20 c0 0f 50      	v.mov.b32	vreg63, 0x0
     4b0: 00 00 00 00 20 00 10 50      	v.mov.b32	vreg64, 0x0
     4b8: 00 00 00 00 20 40 10 50      	v.mov.b32	vreg65, 0x0
     4c0: 00 00 00 00 20 80 10 50      	v.mov.b32	vreg66, 0x0
     4c8: 00 00 00 00 20 c0 10 50      	v.mov.b32	vreg67, 0x0
     4d0: 00 00 00 00 20 00 11 50      	v.mov.b32	vreg68, 0x0
     4d8: 00 00 00 00 20 40 11 50      	v.mov.b32	vreg69, 0x0
     4e0: 00 00 00 00 20 80 0d 50      	v.mov.b32	vreg54, 0x0
     4e8: 00 00 00 00 20 c0 0d 50      	v.mov.b32	vreg55, 0x0
     4f0: 00 00 00 00 20 00 0e 50      	v.mov.b32	vreg56, 0x0
     4f8: 00 00 00 00 20 40 0e 50      	v.mov.b32	vreg57, 0x0
     500: 00 00 00 00 20 80 0e 50      	v.mov.b32	vreg58, 0x0
     508: 00 00 00 00 20 c0 0e 50      	v.mov.b32	vreg59, 0x0
     510: 00 00 00 00 20 00 0f 50      	v.mov.b32	vreg60, 0x0
     518: 00 00 00 00 20 40 0f 50      	v.mov.b32	vreg61, 0x0
     520: 00 00 00 00 20 80 0b 50      	v.mov.b32	vreg46, 0x0
     528: 00 00 00 00 20 c0 0b 50      	v.mov.b32	vreg47, 0x0
     530: 00 00 00 00 20 00 0c 50      	v.mov.b32	vreg48, 0x0
     538: 00 00 00 00 20 40 0c 50      	v.mov.b32	vreg49, 0x0
     540: 00 00 00 00 20 80 0c 50      	v.mov.b32	vreg50, 0x0
     548: 00 00 00 00 20 c0 0c 50      	v.mov.b32	vreg51, 0x0
     550: 00 00 00 00 20 00 0d 50      	v.mov.b32	vreg52, 0x0
     558: 00 00 00 00 20 40 0d 50      	v.mov.b32	vreg53, 0x0
     560: 00 00 00 00 20 00 09 50      	v.mov.b32	vreg36, 0x0
     568: 00 00 00 00 20 40 09 50      	v.mov.b32	vreg37, 0x0
     570: 00 00 00 00 20 80 09 50      	v.mov.b32	vreg38, 0x0
     578: 00 00 00 00 20 c0 09 50      	v.mov.b32	vreg39, 0x0
     580: 00 00 00 00 20 00 0a 50      	v.mov.b32	vreg40, 0x0
     588: 00 00 00 00 20 40 0a 50      	v.mov.b32	vreg41, 0x0
     590: 00 00 00 00 20 80 0a 50      	v.mov.b32	vreg42, 0x0
     598: 00 00 00 00 20 c0 0a 50      	v.mov.b32	vreg43, 0x0
     5a0: 00 00 00 00 20 00 07 50      	v.mov.b32	vreg28, 0x0
     5a8: 00 00 00 00 20 40 07 50      	v.mov.b32	vreg29, 0x0
     5b0: 00 00 00 00 20 80 07 50      	v.mov.b32	vreg30, 0x0
     5b8: 00 00 00 00 20 c0 07 50      	v.mov.b32	vreg31, 0x0
     5c0: 00 00 00 00 20 00 08 50      	v.mov.b32	vreg32, 0x0
     5c8: 00 00 00 00 20 40 08 50      	v.mov.b32	vreg33, 0x0
     5d0: 00 00 00 00 20 80 08 50      	v.mov.b32	vreg34, 0x0
     5d8: 00 00 00 00 20 c0 08 50      	v.mov.b32	vreg35, 0x0
     5e0: 00 00 00 00 20 00 01 50      	v.mov.b32	vreg4, 0x0
     5e8: 00 00 00 00 20 40 01 50      	v.mov.b32	vreg5, 0x0
     5f0: 00 00 00 00 20 80 01 50      	v.mov.b32	vreg6, 0x0
     5f8: 00 00 00 00 20 c0 01 50      	v.mov.b32	vreg7, 0x0
     600: 00 00 00 00 20 00 02 50      	v.mov.b32	vreg8, 0x0
     608: 00 00 00 00 20 40 02 50      	v.mov.b32	vreg9, 0x0
     610: 00 00 00 00 20 80 02 50      	v.mov.b32	vreg10, 0x0
     618: 00 00 00 00 20 c0 02 50      	v.mov.b32	vreg11, 0x0
     620: 00 00 00 00 20 00 03 50      	v.mov.b32	vreg12, 0x0
     628: 00 00 00 00 20 40 03 50      	v.mov.b32	vreg13, 0x0
     630: 00 00 00 00 20 80 03 50      	v.mov.b32	vreg14, 0x0
     638: 00 00 00 00 20 c0 03 50      	v.mov.b32	vreg15, 0x0
     640: 00 00 00 00 20 00 04 50      	v.mov.b32	vreg16, 0x0
     648: 00 00 00 00 20 40 04 50      	v.mov.b32	vreg17, 0x0
     650: 00 00 00 00 20 80 04 50      	v.mov.b32	vreg18, 0x0
     658: 00 00 00 00 20 c0 04 50      	v.mov.b32	vreg19, 0x0
     660: 00 00 00 00 20 00 05 50      	v.mov.b32	vreg20, 0x0
     668: 00 00 00 00 20 40 05 50      	v.mov.b32	vreg21, 0x0
     670: 00 00 00 00 20 80 05 50      	v.mov.b32	vreg22, 0x0
     678: 00 00 00 00 20 c0 05 50      	v.mov.b32	vreg23, 0x0
     680: 00 00 00 00 20 00 06 50      	v.mov.b32	vreg24, 0x0
     688: 00 00 00 00 20 40 06 50      	v.mov.b32	vreg25, 0x0
     690: 00 00 00 00 20 80 06 50      	v.mov.b32	vreg26, 0x0
     698: 00 00 00 00 20 c0 06 50      	v.mov.b32	vreg27, 0x0

00000000000006a0 <BB0_1>:
     6a0: 00 60 00 00 a0 87 40 20      	s.add.i32	sreg2, sreg30, 0x6000
     6a8: 00 60 00 00 a0 c7 08 26      	s.and.b32	sreg35, sreg30, 0x6000
     6b0: 00 00 80 03 c0 48 4a 26      	s.or.b32	sreg41, sreg35, sreg7
     6b8: 00 00 80 04 c0 c8 48 20      	s.add.i32	sreg35, sreg35, sreg9
     6c0: 00 60 00 00 a0 80 00 26      	s.and.b32	sreg2, sreg2, 0x6000
     6c8: 01 00 00 00 a0 c0 87 28      	s.shll.b32	sreg31, sreg2, 0x1
     6d0: 01 00 00 00 60 4a 8a 28      	s.shll.b32	sreg41, sreg41, 0x1
     6d8: 01 00 00 00 e0 c8 88 28      	s.shll.b32	sreg35, sreg35, 0x1
     6e0: 00 00 80 11 00 fe 48 20      	s.add.i32	sreg35, c0x0, sreg35
     6e8: 00 00 80 14 00 7e 4a 20      	s.add.i32	sreg41, c0x0, sreg41
     6f0: 00 00 80 0f c0 80 40 20      	s.add.i32	sreg2, sreg3, sreg31
     6f8: 00 00 00 00 00 00 00 08      	s.nop
     700: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     708: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     710: 00 00 00 00 80 80 3c 18      	s.mov.b32	x0, sreg2
     718: 00 00 80 0f 00 c2 47 20      	s.add.i32	sreg31, sreg8, sreg31
     720: 00 04 00 00 60 0a 4b 20      	s.add.i32	sreg44, sreg41, 0x400
     728: 00 08 00 00 60 4a 4b 20      	s.add.i32	sreg45, sreg41, 0x800
     730: 00 0c 00 00 60 8a 4b 20      	s.add.i32	sreg46, sreg41, 0xc00
     738: 00 00 01 00 e0 c8 4b 20      	s.add.i32	sreg47, sreg35, 0x10000
     740: 20 00 01 00 e0 08 4c 20      	s.add.i32	sreg48, sreg35, 0x10020
     748: 40 00 01 00 e0 48 4c 20      	s.add.i32	sreg49, sreg35, 0x10040
     750: 81 02 02 04 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[20:27], sreg[4:11]
     758: 60 00 01 00 e0 88 4e 20      	s.add.i32	sreg58, sreg35, 0x10060
     760: 20 00 00 00 60 ca 4e 20      	s.add.i32	sreg59, sreg41, 0x20
     768: 20 04 00 00 60 ca 4f 20      	s.add.i32	sreg63, sreg41, 0x420
     770: 20 08 00 00 60 0a 50 20      	s.add.i32	sreg64, sreg41, 0x820
     778: 00 08 01 00 e0 48 50 20      	s.add.i32	sreg65, sreg35, 0x10800
     780: 20 08 01 00 e0 88 50 20      	s.add.i32	sreg66, sreg35, 0x10820
     788: 40 08 01 00 e0 c8 50 20      	s.add.i32	sreg67, sreg35, 0x10840
     790: 00 00 00 00 20 40 0f 18      	s.mov.b32	sreg61, 0x0
     798: 00 00 00 02 20 80 0f 18      	s.mov.b32	sreg62, 0x2000000
     7a0: 04 00 00 00 60 8a 00 28      	s.shrl.b32	sreg2, sreg41, 0x4
     7a8: 20 0c 00 00 60 4a 4a 20      	s.add.i32	sreg41, sreg41, 0xc20
     7b0: 60 08 01 00 e0 c8 48 20      	s.add.i32	sreg35, sreg35, 0x10860
     7b8: 04 00 00 00 60 4a 0a 28      	s.shrl.b32	sreg41, sreg41, 0x4
     7c0: 04 00 00 00 e0 c8 08 28      	s.shrl.b32	sreg35, sreg35, 0x4
     7c8: 00 20 00 00 a0 87 47 20      	s.add.i32	sreg30, sreg30, 0x2000
     7d0: 00 00 00 00 c0 87 3c 18      	s.mov.b32	x0, sreg31
     7d8: 04 00 00 00 20 cb 07 28      	s.shrl.b32	sreg31, sreg44, 0x4
     7e0: 04 00 00 00 60 0b 0b 28      	s.shrl.b32	sreg44, sreg45, 0x4
     7e8: 04 00 00 00 a0 4b 0b 28      	s.shrl.b32	sreg45, sreg46, 0x4
     7f0: 04 00 00 00 e0 8b 0b 28      	s.shrl.b32	sreg46, sreg47, 0x4
     7f8: 04 00 00 00 20 cc 0b 28      	s.shrl.b32	sreg47, sreg48, 0x4
     800: 04 00 00 00 60 0c 0c 28      	s.shrl.b32	sreg48, sreg49, 0x4
     808: 04 00 00 00 a0 4e 0c 28      	s.shrl.b32	sreg49, sreg58, 0x4
     810: 04 00 00 00 e0 8e 0e 28      	s.shrl.b32	sreg58, sreg59, 0x4
     818: 04 00 00 00 e0 cf 0e 28      	s.shrl.b32	sreg59, sreg63, 0x4
     820: 04 00 00 00 20 d0 0f 28      	s.shrl.b32	sreg63, sreg64, 0x4
     828: 04 00 00 00 60 10 10 28      	s.shrl.b32	sreg64, sreg65, 0x4
     830: 04 00 00 00 a0 50 10 28      	s.shrl.b32	sreg65, sreg66, 0x4
     838: 04 00 00 00 e0 90 10 28      	s.shrl.b32	sreg66, sreg67, 0x4
     840: 81 01 02 3c 01 00 80 cf      	vmem.aiu.ld.tsm.l0.p0.2d.b8.kp1.pref128	sreg[12:19], sreg[60:67]
     848: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     850: 03 00 00 00 00 40 f0 08      	s.wait	commit_group(3)
     858: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     860: 40 00 00 00 20 06 46 20      	s.add.i32	sreg24, sreg24, 0x40
     868: 80 03 00 02 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg2] @sreg28
     870: 80 03 00 1f 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg31] @sreg28
     878: 80 03 00 2c 00 80 e3 ee      	tsm.ld.swzl.b32x4.trans0	vreg[142:145], [sreg44] @sreg28
     880: 20 00 00 00 a0 83 43 20      	s.add.i32	sreg14, sreg14, 0x20
     888: 80 03 00 2d 00 80 e4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[146:149], [sreg45] @sreg28
     890: a0 03 04 2e 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg46] @sreg29
     898: 00 a0 00 00 20 46 c4 2f      	s.cmp.eq.i32	sreg2, sreg24, 0x2000
     8a0: a0 03 04 2f 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg47] @sreg29
     8a8: a0 03 04 30 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg48] @sreg29
     8b0: a0 03 04 31 01 80 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[162:165], [sreg49] @sreg29
     8b8: 80 03 00 3a 00 80 e9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[166:169], [sreg58] @sreg28
     8c0: 80 03 00 3b 00 80 ea ee      	tsm.ld.swzl.b32x4.trans0	vreg[170:173], [sreg59] @sreg28
     8c8: 80 03 00 3f 00 80 eb ee      	tsm.ld.swzl.b32x4.trans0	vreg[174:177], [sreg63] @sreg28
     8d0: 80 03 00 29 00 80 ec ee      	tsm.ld.swzl.b32x4.trans0	vreg[178:181], [sreg41] @sreg28
     8d8: a0 03 04 40 01 80 ed ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[182:185], [sreg64] @sreg29
     8e0: a0 03 04 41 01 80 ee ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[186:189], [sreg65] @sreg29
     8e8: a0 03 04 42 01 80 ef ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[190:193], [sreg66] @sreg29
     8f0: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     8f8: 00 84 5d cb 85 a1 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[134:137].reuse, vreg[150:153], vreg[118:125]
     900: a0 03 04 23 01 80 f0 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[194:197], [sreg35] @sreg29
     908: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
     910: 00 84 5f cd 85 a1 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[134:137].reuse, vreg[154:157], vreg[126:133]
     918: 09 00 00 00 00 40 c0 08      	s.wait	tsmcnt(9)
     920: 00 84 5b cf 84 a1 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[134:137], vreg[158:161], vreg[110:117]
     928: 00 84 57 cb 84 a2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[138:141], vreg[150:153], vreg[94:101]
     930: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     938: 00 84 59 d1 84 a1 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[134:137], vreg[162:165], vreg[102:109]
     940: 00 84 55 cd 85 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[138:141].reuse, vreg[154:157], vreg[86:93]
     948: 00 84 53 cf 85 a2 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[138:141].reuse, vreg[158:161], vreg[78:85]
     950: 00 84 51 d1 84 a2 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[138:141], vreg[162:165], vreg[70:77]
     958: 00 84 4f cb 85 a3 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[142:145].reuse, vreg[150:153], vreg[62:69]
     960: 00 84 4d cd 85 a3 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[142:145].reuse, vreg[154:157], vreg[54:61]
     968: 00 84 4b cf 85 a3 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[142:145].reuse, vreg[158:161], vreg[46:53]
     970: 00 04 49 d1 84 23 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[142:145], vreg[162:165], vreg[36:43]
     978: 00 04 47 cb 85 24 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[146:149].reuse, vreg[150:153], vreg[28:35]
     980: 00 04 41 cd 85 24 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[146:149].reuse, vreg[154:157], vreg[4:11]
     988: 00 04 43 cf 85 24 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[146:149].reuse, vreg[158:161], vreg[12:19]
     990: 00 04 45 d1 84 24 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[146:149], vreg[162:165], vreg[20:27]
     998: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
     9a0: 00 84 5d db 85 a9 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[166:169].reuse, vreg[182:185], vreg[118:125]
     9a8: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
     9b0: 00 84 5f dd 85 a9 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[166:169].reuse, vreg[186:189], vreg[126:133]
     9b8: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
     9c0: 00 84 5b df 84 a9 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[166:169], vreg[190:193], vreg[110:117]
     9c8: 00 84 57 db 84 aa d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[170:173], vreg[182:185], vreg[94:101]
     9d0: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     9d8: 00 84 59 e1 84 a9 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[166:169], vreg[194:197], vreg[102:109]
     9e0: 00 84 55 dd 85 aa d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[170:173].reuse, vreg[186:189], vreg[86:93]
     9e8: 00 84 53 df 85 aa d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[170:173].reuse, vreg[190:193], vreg[78:85]
     9f0: 00 84 51 e1 84 aa d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[170:173], vreg[194:197], vreg[70:77]
     9f8: 00 84 4f db 85 ab cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[174:177].reuse, vreg[182:185], vreg[62:69]
     a00: 00 84 4d dd 85 ab cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[174:177].reuse, vreg[186:189], vreg[54:61]
     a08: 00 84 4b df 85 ab cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[174:177].reuse, vreg[190:193], vreg[46:53]
     a10: 00 04 49 e1 84 2b c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[174:177], vreg[194:197], vreg[36:43]
     a18: 00 04 47 db 85 2c c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[178:181].reuse, vreg[182:185], vreg[28:35]
     a20: 00 04 41 dd 85 2c c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[178:181].reuse, vreg[186:189], vreg[4:11]
     a28: 00 04 43 df 85 2c c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[178:181].reuse, vreg[190:193], vreg[12:19]
     a30: 00 04 45 e1 84 2c c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[178:181], vreg[194:197], vreg[20:27]
     a38: 8c ff 0f 10 20 80 00 09      	s.cbr.az	sreg2, 0xfff8c <BB0_1>
     a40: 01 00 00 00 e0 81 80 28      	s.shll.b32	sreg2, sreg7, 0x1
     a48: 00 00 00 01 00 fe 40 20      	s.add.i32	sreg3, c0x0, sreg2
     a50: 00 40 00 00 e0 80 40 20      	s.add.i32	sreg2, sreg3, 0x4000
     a58: 02 00 00 00 00 40 f0 08      	s.wait	commit_group(2)
     a60: 00 00 00 00 00 00 00 08      	s.nop
     a68: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     a70: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     a78: 00 44 00 00 e0 40 41 20      	s.add.i32	sreg5, sreg3, 0x4400
     a80: 04 00 00 00 a0 80 00 28      	s.shrl.b32	sreg2, sreg2, 0x4
     a88: 01 00 08 80 20 00 01 18      	s.mov.b32	sreg4, 0x80080001
     a90: 00 48 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x4800
     a98: 00 4c 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x4c00
     aa0: 04 00 00 00 60 41 01 28      	s.shrl.b32	sreg5, sreg5, 0x4
     aa8: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     ab0: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     ab8: 80 00 00 02 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg2] @sreg4
     ac0: 0d 00 00 00 20 4b 8b a2      	v.shll.b32	vreg45, vreg44, 0xd
     ac8: 80 00 00 05 00 80 e2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[138:141], [sreg5] @sreg4
     ad0: 80 00 00 06 00 80 e3 ee      	tsm.ld.swzl.b32x4.trans0	vreg[142:145], [sreg6] @sreg4
     ad8: 80 00 00 07 00 80 e4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[146:149], [sreg7] @sreg4
     ae0: 01 00 00 00 60 82 80 28      	s.shll.b32	sreg2, sreg9, 0x1
     ae8: 20 44 00 00 e0 40 42 20      	s.add.i32	sreg9, sreg3, 0x4420
     af0: 00 00 00 01 00 7e 41 20      	s.add.i32	sreg5, c0x0, sreg2
     af8: 00 40 01 00 60 81 40 20      	s.add.i32	sreg2, sreg5, 0x14000
     b00: 20 40 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x14020
     b08: 04 00 00 00 a0 00 02 28      	s.shrl.b32	sreg8, sreg2, 0x4
     b10: 40 40 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x14040
     b18: 01 00 10 00 20 80 00 18      	s.mov.b32	sreg2, 0x100001
     b20: 40 00 04 08 01 80 e5 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[150:153], [sreg8] @sreg2
     b28: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     b30: 40 00 04 06 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg6] @sreg2
     b38: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     b40: 40 00 04 07 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg7] @sreg2
     b48: 60 40 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x14060
     b50: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     b58: 40 00 04 08 01 80 e8 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[162:165], [sreg8] @sreg2
     b60: 20 40 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x4020
     b68: 04 00 00 00 60 c2 01 28      	s.shrl.b32	sreg7, sreg9, 0x4
     b70: 20 48 00 00 e0 40 42 20      	s.add.i32	sreg9, sreg3, 0x4820
     b78: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     b80: 80 00 00 06 00 80 e9 ee      	tsm.ld.swzl.b32x4.trans0	vreg[166:169], [sreg6] @sreg4
     b88: 80 00 00 07 00 80 ea ee      	tsm.ld.swzl.b32x4.trans0	vreg[170:173], [sreg7] @sreg4
     b90: 04 00 00 00 60 02 02 28      	s.shrl.b32	sreg8, sreg9, 0x4
     b98: 80 00 00 08 00 80 eb ee      	tsm.ld.swzl.b32x4.trans0	vreg[174:177], [sreg8] @sreg4
     ba0: 06 00 00 00 00 40 c0 08      	s.wait	tsmcnt(6)
     ba8: 00 84 5d cb 85 a1 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[134:137].reuse, vreg[150:153], vreg[118:125]
     bb0: 20 4c 00 00 e0 40 42 20      	s.add.i32	sreg9, sreg3, 0x4c20
     bb8: 04 00 00 00 60 82 01 28      	s.shrl.b32	sreg6, sreg9, 0x4
     bc0: 80 00 00 06 00 80 ec ee      	tsm.ld.swzl.b32x4.trans0	vreg[178:181], [sreg6] @sreg4
     bc8: 05 00 00 00 00 40 c0 08      	s.wait	tsmcnt(5)
     bd0: 00 84 5b cf 84 a1 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[134:137], vreg[158:161], vreg[110:117]
     bd8: 00 48 01 00 60 41 42 20      	s.add.i32	sreg9, sreg5, 0x14800
     be0: 04 00 00 00 60 c2 01 28      	s.shrl.b32	sreg7, sreg9, 0x4
     be8: 40 00 04 07 01 80 ed ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[182:185], [sreg7] @sreg2
     bf0: 00 84 57 cb 86 a2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[138:141], vreg[150:153].reuse, vreg[94:101]
     bf8: 20 48 01 00 60 41 42 20      	s.add.i32	sreg9, sreg5, 0x14820
     c00: 04 00 00 00 60 02 02 28      	s.shrl.b32	sreg8, sreg9, 0x4
     c08: 40 00 04 08 01 80 ee ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[186:189], [sreg8] @sreg2
     c10: 00 84 4f cb 84 a3 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[142:145], vreg[150:153], vreg[62:69]
     c18: 40 48 01 00 60 41 42 20      	s.add.i32	sreg9, sreg5, 0x14840
     c20: 04 00 00 00 60 82 01 28      	s.shrl.b32	sreg6, sreg9, 0x4
     c28: 40 00 04 06 01 80 ef ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[190:193], [sreg6] @sreg2
     c30: 00 84 53 cf 86 a2 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[138:141], vreg[158:161].reuse, vreg[78:85]
     c38: 60 48 01 00 60 41 42 20      	s.add.i32	sreg9, sreg5, 0x14860
     c40: 04 00 00 00 60 c2 01 28      	s.shrl.b32	sreg7, sreg9, 0x4
     c48: 40 00 04 07 01 80 f0 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[194:197], [sreg7] @sreg2
     c50: 00 84 4b cf 84 a3 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[142:145], vreg[158:161], vreg[46:53]
     c58: 01 00 00 00 00 40 f0 08      	s.wait	commit_group(1)
     c60: 00 00 00 00 00 00 00 08      	s.nop
     c68: 00 80 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x8000
     c70: 00 04 47 cb 85 24 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[146:149].reuse, vreg[150:153], vreg[28:35]
     c78: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     c80: 00 88 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0x8800
     c88: 00 84 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x8400
     c90: 00 04 43 cf 84 24 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[146:149], vreg[158:161], vreg[12:19]
     c98: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     ca0: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     ca8: 00 84 5f cd 85 a1 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[134:137].reuse, vreg[154:157], vreg[126:133]
     cb0: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     cb8: 00 84 59 d1 84 a1 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[134:137], vreg[162:165], vreg[102:109]
     cc0: 00 84 55 cd 85 a2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[138:141].reuse, vreg[154:157], vreg[86:93]
     cc8: 00 84 51 d1 84 a2 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[138:141], vreg[162:165], vreg[70:77]
     cd0: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     cd8: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     ce0: 00 84 4d cd 85 a3 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[142:145].reuse, vreg[154:157], vreg[54:61]
     ce8: 00 04 49 d1 84 23 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[142:145], vreg[162:165], vreg[36:43]
     cf0: 80 00 00 06 00 80 e5 ee      	tsm.ld.swzl.b32x4.trans0	vreg[150:153], [sreg6] @sreg4
     cf8: 00 04 41 cd 85 24 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[146:149].reuse, vreg[154:157], vreg[4:11]
     d00: 80 00 00 07 00 80 e7 ee      	tsm.ld.swzl.b32x4.trans0	vreg[158:161], [sreg7] @sreg4
     d08: 80 00 00 08 00 80 f1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[198:201], [sreg8] @sreg4
     d10: 00 04 45 d1 84 24 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[146:149], vreg[162:165], vreg[20:27]
     d18: 00 8c 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x8c00
     d20: 00 84 5d db 85 a9 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[166:169].reuse, vreg[182:185], vreg[118:125]
     d28: 00 80 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x18000
     d30: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     d38: 80 00 00 06 00 80 f8 ee      	tsm.ld.swzl.b32x4.trans0	vreg[226:229], [sreg6] @sreg4
     d40: 00 84 5f dd 85 a9 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[166:169].reuse, vreg[186:189], vreg[126:133]
     d48: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     d50: 40 00 04 07 01 80 f3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[206:209], [sreg7] @sreg2
     d58: 20 80 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18020
     d60: 00 84 5b df 85 a9 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[166:169].reuse, vreg[190:193], vreg[110:117]
     d68: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     d70: 40 00 04 08 01 80 f9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[230:233], [sreg8] @sreg2
     d78: 40 80 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x18040
     d80: 00 84 59 e1 84 a9 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[166:169], vreg[194:197], vreg[102:109]
     d88: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     d90: 40 00 04 06 01 80 fa ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[234:237], [sreg6] @sreg2
     d98: 60 80 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x18060
     da0: 00 84 57 db 85 aa d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[170:173].reuse, vreg[182:185], vreg[94:101]
     da8: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     db0: 40 00 04 07 01 80 fb ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[238:241], [sreg7] @sreg2
     db8: 20 80 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0x8020
     dc0: 00 84 55 dd 85 aa d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[170:173].reuse, vreg[186:189], vreg[86:93]
     dc8: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     dd0: 80 00 00 08 00 80 f6 ee      	tsm.ld.swzl.b32x4.trans0	vreg[218:221], [sreg8] @sreg4
     dd8: 20 84 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0x8420
     de0: 00 84 53 df 85 aa d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[170:173].reuse, vreg[190:193], vreg[78:85]
     de8: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     df0: 80 00 00 06 00 80 f2 ee      	tsm.ld.swzl.b32x4.trans0	vreg[202:205], [sreg6] @sreg4
     df8: 20 88 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0x8820
     e00: 00 84 51 e1 84 aa d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[170:173], vreg[194:197], vreg[70:77]
     e08: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     e10: 80 00 00 07 00 80 e8 ee      	tsm.ld.swzl.b32x4.trans0	vreg[162:165], [sreg7] @sreg4
     e18: 20 8c 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0x8c20
     e20: 00 84 4f db 86 ab cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[174:177], vreg[182:185].reuse, vreg[62:69]
     e28: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     e30: 80 00 00 08 00 80 e1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[134:137], [sreg8] @sreg4
     e38: 00 88 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x18800
     e40: 00 04 47 db 84 2c c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[178:181], vreg[182:185], vreg[28:35]
     e48: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     e50: 40 00 04 06 01 80 e6 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[154:157], [sreg6] @sreg2
     e58: 20 88 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x18820
     e60: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     e68: 00 84 5d e7 85 a5 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[150:153].reuse, vreg[206:209], vreg[118:125]
     e70: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     e78: 40 00 04 07 01 80 e4 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[146:149], [sreg7] @sreg2
     e80: 40 88 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x18840
     e88: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     e90: 00 84 5f f3 85 a5 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[150:153].reuse, vreg[230:233], vreg[126:133]
     e98: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     ea0: 40 00 04 08 01 80 e3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[142:145], [sreg8] @sreg2
     ea8: 60 88 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x18860
     eb0: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     eb8: 00 84 5b f5 85 a5 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[150:153].reuse, vreg[234:237], vreg[110:117]
     ec0: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     ec8: 40 00 04 06 01 80 e2 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[138:141], [sreg6] @sreg2
     ed0: 00 00 00 00 00 00 80 ce      	vmem.acp.commit.grp
     ed8: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
     ee0: 00 84 59 f7 84 a5 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[150:153], vreg[238:241], vreg[102:109]
     ee8: 00 00 00 00 00 40 f0 08      	s.wait	commit_group(0)
     ef0: 00 00 00 00 00 00 00 08      	s.nop
     ef8: 00 c0 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0xc000
     f00: 00 84 4d dd 85 ab cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[174:177].reuse, vreg[186:189], vreg[54:61]
     f08: 00 c8 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0xc800
     f10: 04 00 00 00 e0 81 01 28      	s.shrl.b32	sreg6, sreg7, 0x4
     f18: 00 c4 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0xc400
     f20: 00 84 4b df 85 ab cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[174:177].reuse, vreg[190:193], vreg[46:53]
     f28: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     f30: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     f38: 00 04 49 e1 84 2b c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[174:177], vreg[194:197], vreg[36:43]
     f40: 00 04 41 dd 85 2c c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[178:181].reuse, vreg[186:189], vreg[4:11]
     f48: 00 04 43 df 85 2c c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[178:181].reuse, vreg[190:193], vreg[12:19]
     f50: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
     f58: 00 00 00 00 20 00 c0 0b      	s.blksyn.defer	0x0, 0x0
     f60: 00 04 45 e1 84 2c c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[178:181], vreg[194:197], vreg[20:27]
     f68: 00 84 57 e7 85 a7 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[158:161].reuse, vreg[206:209], vreg[94:101]
     f70: 80 00 00 06 00 80 f7 ee      	tsm.ld.swzl.b32x4.trans0	vreg[222:225], [sreg6] @sreg4
     f78: 00 84 55 f3 85 a7 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[158:161].reuse, vreg[230:233], vreg[86:93]
     f80: 80 00 00 07 00 80 f4 ee      	tsm.ld.swzl.b32x4.trans0	vreg[210:213], [sreg7] @sreg4
     f88: 80 00 00 08 00 80 ed ee      	tsm.ld.swzl.b32x4.trans0	vreg[182:185], [sreg8] @sreg4
     f90: 00 84 53 f5 85 a7 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[158:161].reuse, vreg[234:237], vreg[78:85]
     f98: 00 cc 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0xcc00
     fa0: 00 84 51 f7 84 a7 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[158:161], vreg[238:241], vreg[70:77]
     fa8: 00 c0 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x1c000
     fb0: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
     fb8: 80 00 00 06 00 80 e5 ee      	tsm.ld.swzl.b32x4.trans0	vreg[150:153], [sreg6] @sreg4
     fc0: 00 84 4f e7 85 b1 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[198:201].reuse, vreg[206:209], vreg[62:69]
     fc8: 20 c0 01 00 60 01 42 20      	s.add.i32	sreg8, sreg5, 0x1c020
     fd0: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
     fd8: 40 00 04 07 01 80 ec ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[178:181], [sreg7] @sreg2
     fe0: 00 84 4d f3 85 b1 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[198:201].reuse, vreg[230:233], vreg[54:61]
     fe8: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
     ff0: 40 00 04 08 01 80 ea ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[170:173], [sreg8] @sreg2
     ff8: 40 c0 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x1c040
    1000: 00 84 4b f5 85 b1 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[198:201].reuse, vreg[234:237], vreg[46:53]
    1008: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
    1010: 40 00 04 06 01 80 e9 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[166:169], [sreg6] @sreg2
    1018: 60 c0 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x1c060
    1020: 00 04 49 f7 84 31 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[198:201], vreg[238:241], vreg[36:43]
    1028: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
    1030: 40 00 04 07 01 80 e7 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[158:161], [sreg7] @sreg2
    1038: 20 c0 00 00 e0 00 42 20      	s.add.i32	sreg8, sreg3, 0xc020
    1040: 00 04 47 e7 84 38 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[226:229], vreg[206:209], vreg[28:35]
    1048: 04 00 00 00 20 02 02 28      	s.shrl.b32	sreg8, sreg8, 0x4
    1050: 80 00 00 08 00 80 fc ee      	tsm.ld.swzl.b32x4.trans0	vreg[242:245], [sreg8] @sreg4
    1058: 20 c4 00 00 e0 80 41 20      	s.add.i32	sreg6, sreg3, 0xc420
    1060: 00 84 5d cd 85 b6 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[218:221].reuse, vreg[154:157], vreg[118:125]
    1068: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
    1070: 80 00 00 06 00 80 f5 ee      	tsm.ld.swzl.b32x4.trans0	vreg[214:217], [sreg6] @sreg4
    1078: 20 c8 00 00 e0 c0 41 20      	s.add.i32	sreg7, sreg3, 0xc820
    1080: 00 84 5f c9 85 b6 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[218:221].reuse, vreg[146:149], vreg[126:133]
    1088: 20 cc 00 00 e0 c0 40 20      	s.add.i32	sreg3, sreg3, 0xcc20
    1090: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
    1098: 80 00 00 07 00 80 f1 ee      	tsm.ld.swzl.b32x4.trans0	vreg[198:201], [sreg7] @sreg4
    10a0: 00 84 5b c7 85 b6 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[218:221].reuse, vreg[142:145], vreg[110:117]
    10a8: 04 00 00 00 e0 c0 00 28      	s.shrl.b32	sreg3, sreg3, 0x4
    10b0: 80 00 00 03 00 80 eb ee      	tsm.ld.swzl.b32x4.trans0	vreg[174:177], [sreg3] @sreg4
    10b8: 00 c8 01 00 60 81 41 20      	s.add.i32	sreg6, sreg5, 0x1c800
    10c0: 00 84 59 c5 84 b6 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[218:221], vreg[138:141], vreg[102:109]
    10c8: 04 00 00 00 a0 81 01 28      	s.shrl.b32	sreg6, sreg6, 0x4
    10d0: 40 00 04 06 01 80 f3 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[206:209], [sreg6] @sreg2
    10d8: 20 c8 01 00 60 c1 41 20      	s.add.i32	sreg7, sreg5, 0x1c820
    10e0: 00 04 41 f3 84 38 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[226:229], vreg[230:233], vreg[4:11]
    10e8: 04 00 00 00 e0 c1 01 28      	s.shrl.b32	sreg7, sreg7, 0x4
    10f0: 40 00 04 07 01 80 f0 ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[194:197], [sreg7] @sreg2
    10f8: 40 c8 01 00 60 c1 40 20      	s.add.i32	sreg3, sreg5, 0x1c840
    1100: 00 84 57 cd 85 b2 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[202:205].reuse, vreg[154:157], vreg[94:101]
    1108: 60 c8 01 00 60 01 41 20      	s.add.i32	sreg4, sreg5, 0x1c860
    1110: 04 00 00 00 e0 c0 00 28      	s.shrl.b32	sreg3, sreg3, 0x4
    1118: 40 00 04 03 01 80 ef ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[190:193], [sreg3] @sreg2
    1120: 00 84 55 c9 84 b2 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[202:205], vreg[146:149], vreg[86:93]
    1128: 04 00 00 00 20 01 01 28      	s.shrl.b32	sreg4, sreg4, 0x4
    1130: 40 00 04 04 01 80 ee ee      	tsm.ld.swzl.b32x4.trans_b16	vreg[186:189], [sreg4] @sreg2
    1138: 14 00 00 00 e0 49 81 28      	s.shll.b32	sreg5, sreg39, 0x14
    1140: 00 04 43 f5 85 38 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[226:229].reuse, vreg[234:237], vreg[12:19]
    1148: 08 00 00 00 a0 c9 80 28      	s.shll.b32	sreg3, sreg38, 0x8
    1150: 00 04 45 f7 84 38 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[226:229], vreg[238:241], vreg[20:27]
    1158: 00 00 0c 00 20 80 00 18      	s.mov.b32	sreg2, 0xc0000
    1160: 00 84 53 c7 85 b2 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[202:205].reuse, vreg[142:145], vreg[78:85]
    1168: 00 84 51 c5 84 b2 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[202:205], vreg[138:141], vreg[70:77]
    1170: 0a 00 00 00 21 8b b8 a2      	v.shll.b32	vreg226, vreg44.reuse, 0xa
    1178: 01 00 00 00 20 cb 38 a2      	v.shrl.b32	vreg227, vreg44, 0x1
    1180: 00 70 00 00 a0 b8 38 9a      	v.and.b32	vreg226, vreg226, 0x7000
    1188: 0b 00 00 00 00 40 c0 08      	s.wait	tsmcnt(11)
    1190: 00 84 5d d9 84 b7 dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[222:225], vreg[178:181], vreg[118:125]
    1198: 80 ba f8 16 80 40 4b 67      	v.lop3.b32	vreg45, sreg2, vreg45, vreg226 # 0xea
    11a0: c0 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0xc0
    11a8: 00 c0 80 16 40 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg45, sreg3
    11b0: 00 84 4f cd 85 a8 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[162:165].reuse, vreg[154:157], vreg[62:69]
    11b8: 80 7a cb 71 80 40 4b 67      	v.lop3.b32	vreg45, sreg2, vreg227, vreg45 # 0xea
    11c0: 01 00 00 00 20 0b 8b a2      	v.shll.b32	vreg44, vreg44, 0x1
    11c8: 06 00 00 00 20 80 00 18      	s.mov.b32	sreg2, 0x6
    11d0: 00 84 4d c9 84 a8 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[162:165], vreg[146:149], vreg[54:61]
    11d8: 80 7a 4b 16 80 00 4b 67      	v.lop3.b32	vreg44, sreg2, vreg44, vreg45 # 0xea
    11e0: 00 40 01 16 40 3e 4b 64      	v.madl.i32	vreg44, c0x1, vreg44, sreg5
    11e8: 0a 00 00 00 00 40 c0 08      	s.wait	tsmcnt(10)
    11f0: 00 84 5f d5 85 b7 df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[222:225].reuse, vreg[170:173], vreg[126:133]
    11f8: 00 80 00 00 20 80 0e 18      	s.mov.b32	sreg58, 0x8000
    1200: 00 80 0e 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg58
    1208: 08 80 00 00 20 c0 0e 18      	s.mov.b32	sreg59, 0x8008
    1210: 00 c0 0e 16 42 be 76 64      	v.madl.i32	vreg218, c0x1, vreg44.reuse, sreg59
    1218: 10 80 00 00 20 00 0f 18      	s.mov.b32	sreg60, 0x8010
    1220: 00 00 0f 16 42 fe 76 64      	v.madl.i32	vreg219, c0x1, vreg44.reuse, sreg60
    1228: 09 00 00 00 00 40 c0 08      	s.wait	tsmcnt(9)
    1230: 00 84 5b d3 85 b7 db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[222:225].reuse, vreg[166:169], vreg[110:117]
    1238: 18 80 00 00 20 40 0f 18      	s.mov.b32	sreg61, 0x8018
    1240: 00 40 0f 16 42 3e 77 64      	v.madl.i32	vreg220, c0x1, vreg44.reuse, sreg61
    1248: 08 00 00 00 00 40 c0 08      	s.wait	tsmcnt(8)
    1250: 00 84 59 cf 84 b7 d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[222:225], vreg[158:161], vreg[102:109]
    1258: 00 84 4b c7 85 a8 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[162:165].reuse, vreg[142:145], vreg[46:53]
    1260: 00 04 49 c5 84 28 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[162:165], vreg[138:141], vreg[36:43]
    1268: 00 84 57 d9 85 b4 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[210:213].reuse, vreg[178:181], vreg[94:101]
    1270: 00 84 55 d5 84 b4 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[210:213], vreg[170:173], vreg[86:93]
    1278: 00 04 47 cd 85 21 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[134:137].reuse, vreg[154:157], vreg[28:35]
    1280: 00 04 41 c9 84 21 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[134:137], vreg[146:149], vreg[4:11]
    1288: 00 84 53 d3 85 b4 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[210:213].reuse, vreg[166:169], vreg[78:85]
    1290: 00 84 51 cf 84 b4 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[210:213], vreg[158:161], vreg[70:77]
    1298: 00 04 43 c7 85 21 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[134:137].reuse, vreg[142:145], vreg[12:19]
    12a0: 00 04 45 c5 84 21 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[134:137], vreg[138:141], vreg[20:27]
    12a8: 00 84 4f d9 85 ad cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[182:185].reuse, vreg[178:181], vreg[62:69]
    12b0: 00 84 4d d5 84 ad cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[182:185], vreg[170:173], vreg[54:61]
    12b8: 03 00 00 00 00 40 c0 08      	s.wait	tsmcnt(3)
    12c0: 00 84 5d e7 84 bc dd 70      	v.mma.f32.bf16.m16n16k16	vreg[118:125], vreg[242:245], vreg[206:209], vreg[118:125]
    12c8: 00 84 4b d3 85 ad cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[182:185].reuse, vreg[166:169], vreg[46:53]
    12d0: 48 01 01 00 24 8b dd cc      	vmem.st.b32x2.sign	vreg[118:119], [0x0 + vreg44 * 0x4] @sreg[10:11]
    12d8: 00 04 49 cf 84 2d c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[182:185], vreg[158:161], vreg[36:43]
    12e0: 48 01 01 00 64 0b de cc      	vmem.st.b32x2.sign	vreg[120:121], [0x0 + vreg45 * 0x4] @sreg[10:11]
    12e8: 02 00 00 00 00 40 c0 08      	s.wait	tsmcnt(2)
    12f0: 00 84 5f e1 85 bc df 70      	v.mma.f32.bf16.m16n16k16	vreg[126:133], vreg[242:245].reuse, vreg[194:197], vreg[126:133]
    12f8: 48 01 01 02 24 8b de cc      	vmem.st.b32x2.sign	vreg[122:123], [0x20 + vreg44 * 0x4] @sreg[10:11]
    1300: 01 00 00 00 00 40 c0 08      	s.wait	tsmcnt(1)
    1308: 00 84 5b df 85 bc db 70      	v.mma.f32.bf16.m16n16k16	vreg[110:117], vreg[242:245].reuse, vreg[190:193], vreg[110:117]
    1310: 48 01 01 00 a4 36 df cc      	vmem.st.b32x2.sign	vreg[124:125], [0x0 + vreg218 * 0x4] @sreg[10:11]
    1318: 00 00 00 00 00 40 c0 08      	s.wait	tsmcnt(0)
    1320: 00 84 59 dd 84 bc d9 70      	v.mma.f32.bf16.m16n16k16	vreg[102:109], vreg[242:245], vreg[186:189], vreg[102:109]
    1328: 48 01 01 04 24 8b df cc      	vmem.st.b32x2.sign	vreg[126:127], [0x40 + vreg44 * 0x4] @sreg[10:11]
    1330: 20 80 00 00 20 80 0f 18      	s.mov.b32	sreg62, 0x8020
    1338: 00 80 0f 16 42 be 5d 64      	v.madl.i32	vreg118, c0x1, vreg44.reuse, sreg62
    1340: 00 04 47 d9 85 25 c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[150:153].reuse, vreg[178:181], vreg[28:35]
    1348: 48 01 01 00 e4 36 e0 cc      	vmem.st.b32x2.sign	vreg[128:129], [0x0 + vreg219 * 0x4] @sreg[10:11]
    1350: 28 80 00 00 20 c0 0f 18      	s.mov.b32	sreg63, 0x8028
    1358: 00 c0 0f 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg63
    1360: 30 80 00 00 20 00 12 18      	s.mov.b32	sreg72, 0x8030
    1368: 00 00 12 16 42 fe 5d 64      	v.madl.i32	vreg119, c0x1, vreg44.reuse, sreg72
    1370: 00 04 41 d5 84 25 c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[150:153], vreg[170:173], vreg[4:11]
    1378: 48 01 01 06 24 8b e0 cc      	vmem.st.b32x2.sign	vreg[130:131], [0x60 + vreg44 * 0x4] @sreg[10:11]
    1380: 38 80 00 00 20 40 12 18      	s.mov.b32	sreg73, 0x8038
    1388: 00 40 12 16 42 3e 5e 64      	v.madl.i32	vreg120, c0x1, vreg44.reuse, sreg73
    1390: 00 84 57 e7 85 b5 d7 70      	v.mma.f32.bf16.m16n16k16	vreg[94:101], vreg[214:217].reuse, vreg[206:209], vreg[94:101]
    1398: 48 01 01 00 24 37 e1 cc      	vmem.st.b32x2.sign	vreg[132:133], [0x0 + vreg220 * 0x4] @sreg[10:11]
    13a0: 00 84 55 e1 84 b5 d5 70      	v.mma.f32.bf16.m16n16k16	vreg[86:93], vreg[214:217], vreg[194:197], vreg[86:93]
    13a8: 48 01 01 08 24 8b db cc      	vmem.st.b32x2.sign	vreg[110:111], [0x80 + vreg44 * 0x4] @sreg[10:11]
    13b0: 00 04 43 d3 85 25 c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[150:153].reuse, vreg[166:169], vreg[12:19]
    13b8: 48 01 01 00 a4 1d dc cc      	vmem.st.b32x2.sign	vreg[112:113], [0x0 + vreg118 * 0x4] @sreg[10:11]
    13c0: 00 04 45 cf 84 25 c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[150:153], vreg[158:161], vreg[20:27]
    13c8: 48 01 01 0a 24 8b dc cc      	vmem.st.b32x2.sign	vreg[114:115], [0xa0 + vreg44 * 0x4] @sreg[10:11]
    13d0: 00 84 53 df 85 b5 d3 70      	v.mma.f32.bf16.m16n16k16	vreg[78:85], vreg[214:217].reuse, vreg[190:193], vreg[78:85]
    13d8: 48 01 01 00 64 0b dd cc      	vmem.st.b32x2.sign	vreg[116:117], [0x0 + vreg45 * 0x4] @sreg[10:11]
    13e0: 00 84 51 dd 84 b5 d1 70      	v.mma.f32.bf16.m16n16k16	vreg[70:77], vreg[214:217], vreg[186:189], vreg[70:77]
    13e8: 48 01 01 0c 24 8b d9 cc      	vmem.st.b32x2.sign	vreg[102:103], [0xc0 + vreg44 * 0x4] @sreg[10:11]
    13f0: 00 00 01 00 20 80 12 18      	s.mov.b32	sreg74, 0x10000
    13f8: 00 80 12 16 42 be 5b 64      	v.madl.i32	vreg110, c0x1, vreg44.reuse, sreg74
    1400: 00 80 01 00 20 c0 12 18      	s.mov.b32	sreg75, 0x18000
    1408: 00 c0 12 16 42 fe 5b 64      	v.madl.i32	vreg111, c0x1, vreg44.reuse, sreg75
    1410: 00 84 4f e7 85 b1 cf 70      	v.mma.f32.bf16.m16n16k16	vreg[62:69], vreg[198:201].reuse, vreg[206:209], vreg[62:69]
    1418: 48 01 01 00 e4 1d da cc      	vmem.st.b32x2.sign	vreg[104:105], [0x0 + vreg119 * 0x4] @sreg[10:11]
    1420: 08 00 01 00 20 00 13 18      	s.mov.b32	sreg76, 0x10008
    1428: 00 00 13 16 42 3e 5c 64      	v.madl.i32	vreg112, c0x1, vreg44.reuse, sreg76
    1430: 00 84 4d e1 85 b1 cd 70      	v.mma.f32.bf16.m16n16k16	vreg[54:61], vreg[198:201].reuse, vreg[194:197], vreg[54:61]
    1438: 48 01 01 0e 24 8b da cc      	vmem.st.b32x2.sign	vreg[106:107], [0xe0 + vreg44 * 0x4] @sreg[10:11]
    1440: 00 84 4b df 85 b1 cb 70      	v.mma.f32.bf16.m16n16k16	vreg[46:53], vreg[198:201].reuse, vreg[190:193], vreg[46:53]
    1448: 48 01 01 00 24 1e db cc      	vmem.st.b32x2.sign	vreg[108:109], [0x0 + vreg120 * 0x4] @sreg[10:11]
    1450: 08 80 01 00 20 40 13 18      	s.mov.b32	sreg77, 0x18008
    1458: 00 40 13 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg77
    1460: 00 04 49 dd 84 31 c9 70      	v.mma.f32.bf16.m16n16k16	vreg[36:43], vreg[198:201], vreg[186:189], vreg[36:43]
    1468: 48 01 01 00 a4 9b d7 cc      	vmem.st.b32x2.sign	vreg[94:95], [0x0 + vreg110 * 0x4] @sreg[10:11]
    1470: 10 00 01 00 20 80 13 18      	s.mov.b32	sreg78, 0x10010
    1478: 00 80 13 16 42 be 59 64      	v.madl.i32	vreg102, c0x1, vreg44.reuse, sreg78
    1480: 10 80 01 00 20 c0 13 18      	s.mov.b32	sreg79, 0x18010
    1488: 00 c0 13 16 42 fe 59 64      	v.madl.i32	vreg103, c0x1, vreg44.reuse, sreg79
    1490: 48 01 01 00 e4 1b d8 cc      	vmem.st.b32x2.sign	vreg[96:97], [0x0 + vreg111 * 0x4] @sreg[10:11]
    1498: 00 04 47 e7 85 2b c7 70      	v.mma.f32.bf16.m16n16k16	vreg[28:35], vreg[174:177].reuse, vreg[206:209], vreg[28:35]
    14a0: 18 00 01 00 20 00 16 18      	s.mov.b32	sreg88, 0x10018
    14a8: 00 00 16 16 42 3e 5a 64      	v.madl.i32	vreg104, c0x1, vreg44.reuse, sreg88
    14b0: 48 01 01 00 24 9c d8 cc      	vmem.st.b32x2.sign	vreg[98:99], [0x0 + vreg112 * 0x4] @sreg[10:11]
    14b8: 00 04 41 e1 85 2b c1 70      	v.mma.f32.bf16.m16n16k16	vreg[4:11], vreg[174:177].reuse, vreg[194:197], vreg[4:11]
    14c0: 48 01 01 00 64 0b d9 cc      	vmem.st.b32x2.sign	vreg[100:101], [0x0 + vreg45 * 0x4] @sreg[10:11]
    14c8: 48 01 01 00 a4 99 d5 cc      	vmem.st.b32x2.sign	vreg[86:87], [0x0 + vreg102 * 0x4] @sreg[10:11]
    14d0: 00 04 43 df 85 2b c3 70      	v.mma.f32.bf16.m16n16k16	vreg[12:19], vreg[174:177].reuse, vreg[190:193], vreg[12:19]
    14d8: 48 01 01 00 e4 19 d6 cc      	vmem.st.b32x2.sign	vreg[88:89], [0x0 + vreg103 * 0x4] @sreg[10:11]
    14e0: 18 80 01 00 20 40 16 18      	s.mov.b32	sreg89, 0x18018
    14e8: 00 40 16 16 42 be 57 64      	v.madl.i32	vreg94, c0x1, vreg44.reuse, sreg89
    14f0: 00 04 45 dd 84 2b c5 70      	v.mma.f32.bf16.m16n16k16	vreg[20:27], vreg[174:177], vreg[186:189], vreg[20:27]
    14f8: 48 01 01 00 24 9a d6 cc      	vmem.st.b32x2.sign	vreg[90:91], [0x0 + vreg104 * 0x4] @sreg[10:11]
    1500: 20 00 01 00 20 80 16 18      	s.mov.b32	sreg90, 0x10020
    1508: 00 80 16 16 42 fe 57 64      	v.madl.i32	vreg95, c0x1, vreg44.reuse, sreg90
    1510: 20 80 01 00 20 c0 16 18      	s.mov.b32	sreg91, 0x18020
    1518: 00 c0 16 16 42 3e 58 64      	v.madl.i32	vreg96, c0x1, vreg44.reuse, sreg91
    1520: 48 01 01 00 a4 17 d7 cc      	vmem.st.b32x2.sign	vreg[92:93], [0x0 + vreg94 * 0x4] @sreg[10:11]
    1528: 48 01 01 00 e4 97 d3 cc      	vmem.st.b32x2.sign	vreg[78:79], [0x0 + vreg95 * 0x4] @sreg[10:11]
    1530: 28 00 01 00 20 00 17 18      	s.mov.b32	sreg92, 0x10028
    1538: 00 00 17 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg92
    1540: 48 01 01 00 24 18 d4 cc      	vmem.st.b32x2.sign	vreg[80:81], [0x0 + vreg96 * 0x4] @sreg[10:11]
    1548: 28 80 01 00 20 40 17 18      	s.mov.b32	sreg93, 0x18028
    1550: 00 40 17 16 42 be 55 64      	v.madl.i32	vreg86, c0x1, vreg44.reuse, sreg93
    1558: 30 00 01 00 20 80 17 18      	s.mov.b32	sreg94, 0x10030
    1560: 00 80 17 16 42 fe 55 64      	v.madl.i32	vreg87, c0x1, vreg44.reuse, sreg94
    1568: 48 01 01 00 64 8b d4 cc      	vmem.st.b32x2.sign	vreg[82:83], [0x0 + vreg45 * 0x4] @sreg[10:11]
    1570: 30 80 01 00 20 c0 17 18      	s.mov.b32	sreg95, 0x18030
    1578: 00 c0 17 16 42 3e 56 64      	v.madl.i32	vreg88, c0x1, vreg44.reuse, sreg95
    1580: 38 00 01 00 20 00 1a 18      	s.mov.b32	sreg104, 0x10038
    1588: 00 00 1a 16 42 7e 56 64      	v.madl.i32	vreg89, c0x1, vreg44.reuse, sreg104
    1590: 48 01 01 00 a4 15 d5 cc      	vmem.st.b32x2.sign	vreg[84:85], [0x0 + vreg86 * 0x4] @sreg[10:11]
    1598: 48 01 01 00 e4 95 d1 cc      	vmem.st.b32x2.sign	vreg[70:71], [0x0 + vreg87 * 0x4] @sreg[10:11]
    15a0: 48 01 01 00 24 16 d2 cc      	vmem.st.b32x2.sign	vreg[72:73], [0x0 + vreg88 * 0x4] @sreg[10:11]
    15a8: 38 80 01 00 20 40 1a 18      	s.mov.b32	sreg105, 0x18038
    15b0: 00 40 1a 16 42 be 53 64      	v.madl.i32	vreg78, c0x1, vreg44.reuse, sreg105
    15b8: 00 00 02 00 20 80 1a 18      	s.mov.b32	sreg106, 0x20000
    15c0: 00 80 1a 16 42 fe 53 64      	v.madl.i32	vreg79, c0x1, vreg44.reuse, sreg106
    15c8: 48 01 01 00 64 96 d2 cc      	vmem.st.b32x2.sign	vreg[74:75], [0x0 + vreg89 * 0x4] @sreg[10:11]
    15d0: 08 00 02 00 20 c0 1a 18      	s.mov.b32	sreg107, 0x20008
    15d8: 00 c0 1a 16 42 3e 54 64      	v.madl.i32	vreg80, c0x1, vreg44.reuse, sreg107
    15e0: 48 01 01 00 a4 13 d3 cc      	vmem.st.b32x2.sign	vreg[76:77], [0x0 + vreg78 * 0x4] @sreg[10:11]
    15e8: 00 80 02 00 20 00 1b 18      	s.mov.b32	sreg108, 0x28000
    15f0: 00 00 1b 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg108
    15f8: 48 01 01 00 e4 93 cf cc      	vmem.st.b32x2.sign	vreg[62:63], [0x0 + vreg79 * 0x4] @sreg[10:11]
    1600: 48 01 01 00 64 0b d0 cc      	vmem.st.b32x2.sign	vreg[64:65], [0x0 + vreg45 * 0x4] @sreg[10:11]
    1608: 08 80 02 00 20 40 1b 18      	s.mov.b32	sreg109, 0x28008
    1610: 00 40 1b 16 42 be 51 64      	v.madl.i32	vreg70, c0x1, vreg44.reuse, sreg109
    1618: 10 00 02 00 20 80 1b 18      	s.mov.b32	sreg110, 0x20010
    1620: 00 80 1b 16 42 fe 51 64      	v.madl.i32	vreg71, c0x1, vreg44.reuse, sreg110
    1628: 48 01 01 00 24 94 d0 cc      	vmem.st.b32x2.sign	vreg[66:67], [0x0 + vreg80 * 0x4] @sreg[10:11]
    1630: 10 80 02 00 20 c0 1b 18      	s.mov.b32	sreg111, 0x28010
    1638: 00 c0 1b 16 42 3e 52 64      	v.madl.i32	vreg72, c0x1, vreg44.reuse, sreg111
    1640: 18 00 02 00 20 00 1e 18      	s.mov.b32	sreg120, 0x20018
    1648: 00 00 1e 16 42 7e 52 64      	v.madl.i32	vreg73, c0x1, vreg44.reuse, sreg120
    1650: 48 01 01 00 a4 11 d1 cc      	vmem.st.b32x2.sign	vreg[68:69], [0x0 + vreg70 * 0x4] @sreg[10:11]
    1658: 48 01 01 00 e4 91 cd cc      	vmem.st.b32x2.sign	vreg[54:55], [0x0 + vreg71 * 0x4] @sreg[10:11]
    1660: 48 01 01 00 24 12 ce cc      	vmem.st.b32x2.sign	vreg[56:57], [0x0 + vreg72 * 0x4] @sreg[10:11]
    1668: 18 80 02 00 20 40 1e 18      	s.mov.b32	sreg121, 0x28018
    1670: 00 40 1e 16 42 be 4f 64      	v.madl.i32	vreg62, c0x1, vreg44.reuse, sreg121
    1678: 20 80 02 00 20 80 1e 18      	s.mov.b32	sreg122, 0x28020
    1680: 00 80 1e 16 42 fe 4f 64      	v.madl.i32	vreg63, c0x1, vreg44.reuse, sreg122
    1688: 48 01 01 00 64 92 ce cc      	vmem.st.b32x2.sign	vreg[58:59], [0x0 + vreg73 * 0x4] @sreg[10:11]
    1690: 20 00 02 00 20 c0 1e 18      	s.mov.b32	sreg123, 0x20020
    1698: 00 c0 1e 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg123
    16a0: 28 00 02 00 20 00 1f 18      	s.mov.b32	sreg124, 0x20028
    16a8: 00 00 1f 16 42 3e 50 64      	v.madl.i32	vreg64, c0x1, vreg44.reuse, sreg124
    16b0: 48 01 01 00 a4 0f cf cc      	vmem.st.b32x2.sign	vreg[60:61], [0x0 + vreg62 * 0x4] @sreg[10:11]
    16b8: 48 01 01 00 64 8b cb cc      	vmem.st.b32x2.sign	vreg[46:47], [0x0 + vreg45 * 0x4] @sreg[10:11]
    16c0: 48 01 01 00 e4 0f cc cc      	vmem.st.b32x2.sign	vreg[48:49], [0x0 + vreg63 * 0x4] @sreg[10:11]
    16c8: 28 80 02 00 20 40 1f 18      	s.mov.b32	sreg125, 0x28028
    16d0: 00 40 1f 16 42 be 4d 64      	v.madl.i32	vreg54, c0x1, vreg44.reuse, sreg125
    16d8: 30 00 02 00 20 80 1f 18      	s.mov.b32	sreg126, 0x20030
    16e0: 00 80 1f 16 42 fe 4d 64      	v.madl.i32	vreg55, c0x1, vreg44.reuse, sreg126
    16e8: 48 01 01 00 24 90 cc cc      	vmem.st.b32x2.sign	vreg[50:51], [0x0 + vreg64 * 0x4] @sreg[10:11]
    16f0: 30 80 02 00 20 c0 1f 18      	s.mov.b32	sreg127, 0x28030
    16f8: 00 c0 1f 16 42 3e 4e 64      	v.madl.i32	vreg56, c0x1, vreg44.reuse, sreg127
    1700: 38 00 02 00 20 00 22 18      	s.mov.b32	sreg136, 0x20038
    1708: 00 00 22 16 42 7e 4e 64      	v.madl.i32	vreg57, c0x1, vreg44.reuse, sreg136
    1710: 48 01 01 00 a4 0d cd cc      	vmem.st.b32x2.sign	vreg[52:53], [0x0 + vreg54 * 0x4] @sreg[10:11]
    1718: 48 01 01 00 e4 0d c9 cc      	vmem.st.b32x2.sign	vreg[36:37], [0x0 + vreg55 * 0x4] @sreg[10:11]
    1720: 48 01 01 00 24 8e c9 cc      	vmem.st.b32x2.sign	vreg[38:39], [0x0 + vreg56 * 0x4] @sreg[10:11]
    1728: 38 80 02 00 20 40 22 18      	s.mov.b32	sreg137, 0x28038
    1730: 00 40 22 16 42 7e 4b 64      	v.madl.i32	vreg45, c0x1, vreg44.reuse, sreg137
    1738: 00 00 03 00 20 80 22 18      	s.mov.b32	sreg138, 0x30000
    1740: 00 80 22 16 42 be 4b 64      	v.madl.i32	vreg46, c0x1, vreg44.reuse, sreg138
    1748: 48 01 01 00 64 0e ca cc      	vmem.st.b32x2.sign	vreg[40:41], [0x0 + vreg57 * 0x4] @sreg[10:11]
    1750: 00 80 03 00 20 c0 22 18      	s.mov.b32	sreg139, 0x38000
    1758: 00 c0 22 16 42 fe 4b 64      	v.madl.i32	vreg47, c0x1, vreg44.reuse, sreg139
    1760: 08 00 03 00 20 00 23 18      	s.mov.b32	sreg140, 0x30008
    1768: 00 00 23 16 42 3e 4c 64      	v.madl.i32	vreg48, c0x1, vreg44.reuse, sreg140
    1770: 48 01 01 00 64 8b ca cc      	vmem.st.b32x2.sign	vreg[42:43], [0x0 + vreg45 * 0x4] @sreg[10:11]
    1778: 48 01 01 00 a4 0b c7 cc      	vmem.st.b32x2.sign	vreg[28:29], [0x0 + vreg46 * 0x4] @sreg[10:11]
    1780: 48 01 01 00 e4 8b c7 cc      	vmem.st.b32x2.sign	vreg[30:31], [0x0 + vreg47 * 0x4] @sreg[10:11]
    1788: 08 80 03 00 20 40 23 18      	s.mov.b32	sreg141, 0x38008
    1790: 00 40 23 16 42 3e 49 64      	v.madl.i32	vreg36, c0x1, vreg44.reuse, sreg141
    1798: 10 00 03 00 20 80 23 18      	s.mov.b32	sreg142, 0x30010
    17a0: 00 80 23 16 42 7e 49 64      	v.madl.i32	vreg37, c0x1, vreg44.reuse, sreg142
    17a8: 48 01 01 00 24 0c c8 cc      	vmem.st.b32x2.sign	vreg[32:33], [0x0 + vreg48 * 0x4] @sreg[10:11]
    17b0: 10 80 03 00 20 c0 23 18      	s.mov.b32	sreg143, 0x38010
    17b8: 00 c0 23 16 42 be 49 64      	v.madl.i32	vreg38, c0x1, vreg44.reuse, sreg143
    17c0: 18 00 03 00 20 00 26 18      	s.mov.b32	sreg152, 0x30018
    17c8: 00 00 26 16 42 fe 49 64      	v.madl.i32	vreg39, c0x1, vreg44.reuse, sreg152
    17d0: 48 01 01 00 24 89 c8 cc      	vmem.st.b32x2.sign	vreg[34:35], [0x0 + vreg36 * 0x4] @sreg[10:11]
    17d8: 48 01 01 00 64 09 c1 cc      	vmem.st.b32x2.sign	vreg[4:5], [0x0 + vreg37 * 0x4] @sreg[10:11]
    17e0: 48 01 01 00 a4 89 c1 cc      	vmem.st.b32x2.sign	vreg[6:7], [0x0 + vreg38 * 0x4] @sreg[10:11]
    17e8: 18 80 03 00 20 40 26 18      	s.mov.b32	sreg153, 0x38018
    17f0: 00 40 26 16 42 3e 47 64      	v.madl.i32	vreg28, c0x1, vreg44.reuse, sreg153
    17f8: 20 00 03 00 20 80 26 18      	s.mov.b32	sreg154, 0x30020
    1800: 00 80 26 16 42 7e 47 64      	v.madl.i32	vreg29, c0x1, vreg44.reuse, sreg154
    1808: 48 01 01 00 e4 09 c2 cc      	vmem.st.b32x2.sign	vreg[8:9], [0x0 + vreg39 * 0x4] @sreg[10:11]
    1810: 20 80 03 00 20 c0 26 18      	s.mov.b32	sreg155, 0x38020
    1818: 00 c0 26 16 42 be 47 64      	v.madl.i32	vreg30, c0x1, vreg44.reuse, sreg155
    1820: 28 00 03 00 20 00 27 18      	s.mov.b32	sreg156, 0x30028
    1828: 00 00 27 16 42 fe 47 64      	v.madl.i32	vreg31, c0x1, vreg44.reuse, sreg156
    1830: 48 01 01 00 24 87 c2 cc      	vmem.st.b32x2.sign	vreg[10:11], [0x0 + vreg28 * 0x4] @sreg[10:11]
    1838: 48 01 01 00 64 07 c3 cc      	vmem.st.b32x2.sign	vreg[12:13], [0x0 + vreg29 * 0x4] @sreg[10:11]
    1840: 48 01 01 00 a4 87 c3 cc      	vmem.st.b32x2.sign	vreg[14:15], [0x0 + vreg30 * 0x4] @sreg[10:11]
    1848: 28 80 03 00 20 40 27 18      	s.mov.b32	sreg157, 0x38028
    1850: 00 40 27 16 42 3e 41 64      	v.madl.i32	vreg4, c0x1, vreg44.reuse, sreg157
    1858: 30 00 03 00 20 80 27 18      	s.mov.b32	sreg158, 0x30030
    1860: 00 80 27 16 42 7e 41 64      	v.madl.i32	vreg5, c0x1, vreg44.reuse, sreg158
    1868: 48 01 01 00 e4 07 c4 cc      	vmem.st.b32x2.sign	vreg[16:17], [0x0 + vreg31 * 0x4] @sreg[10:11]
    1870: 30 80 03 00 20 c0 27 18      	s.mov.b32	sreg159, 0x38030
    1878: 00 c0 27 16 42 be 41 64      	v.madl.i32	vreg6, c0x1, vreg44.reuse, sreg159
    1880: 38 00 03 00 20 00 2a 18      	s.mov.b32	sreg168, 0x30038
    1888: 00 00 2a 16 42 fe 41 64      	v.madl.i32	vreg7, c0x1, vreg44.reuse, sreg168
    1890: 48 01 01 00 24 81 c4 cc      	vmem.st.b32x2.sign	vreg[18:19], [0x0 + vreg4 * 0x4] @sreg[10:11]
    1898: 38 80 03 00 20 40 2a 18      	s.mov.b32	sreg169, 0x38038
    18a0: 00 40 2a 16 40 3e 42 64      	v.madl.i32	vreg8, c0x1, vreg44, sreg169
    18a8: 48 01 01 00 64 01 c5 cc      	vmem.st.b32x2.sign	vreg[20:21], [0x0 + vreg5 * 0x4] @sreg[10:11]
    18b0: 48 01 01 00 a4 81 c5 cc      	vmem.st.b32x2.sign	vreg[22:23], [0x0 + vreg6 * 0x4] @sreg[10:11]
    18b8: 48 01 01 00 e4 01 c6 cc      	vmem.st.b32x2.sign	vreg[24:25], [0x0 + vreg7 * 0x4] @sreg[10:11]
    18c0: 48 01 01 00 24 82 c6 cc      	vmem.st.b32x2.sign	vreg[26:27], [0x0 + vreg8 * 0x4] @sreg[10:11]
    18c8: 00 00 00 00 00 00 80 7f      	simt.exit

00000000000018d0 <BB0_3>:
    18d0: 00 00 00 00 00 00 00 08      	s.nop
    18d8: fe ff 0f 30 20 00 00 09      	s.cbr	0xffffe <BB0_3>
    18e0: 00 00 00 00 00 00 00 08      	s.nop
    18e8: 00 00 00 00 00 00 00 08      	s.nop
    18f0: 00 00 00 00 00 00 00 08      	s.nop
    18f8: 00 00 00 00 00 00 00 08      	s.nop
    1900: 00 00 00 00 00 00 00 08      	s.nop
    1908: 00 00 00 00 00 00 00 08      	s.nop
    1910: 00 00 00 00 00 00 00 08      	s.nop
    1918: 00 00 00 00 00 00 00 08      	s.nop
    1920: 00 00 00 00 00 00 00 08      	s.nop
    1928: 00 00 00 00 00 00 00 08      	s.nop
    1930: 00 00 00 00 00 00 00 08      	s.nop
    1938: 00 00 00 00 00 00 00 08      	s.nop
    1940: 00 00 00 00 00 00 00 08      	s.nop
    1948: 00 00 00 00 00 00 00 08      	s.nop
    1950: 00 00 00 00 00 00 00 08      	s.nop
    1958: 00 00 00 00 00 00 00 08      	s.nop
    1960: 00 00 00 00 00 00 00 08      	s.nop
    1968: 00 00 00 00 00 00 00 08      	s.nop
    1970: 00 00 00 00 00 00 00 08      	s.nop
