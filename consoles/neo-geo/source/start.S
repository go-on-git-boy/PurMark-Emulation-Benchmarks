/* start.S : what the cartridge's program begins with */
	.section .text.start,"ax"
	.org 0
	.long 0x10F300,0xC00402,0xC00408,0xC0040E,0xC00414,0xC00426,0xC00426,0xC00426,0xC0041A,0xC00420,0xC00426,0xC00426,0xC00426,0xC00426,0xC00426,0xC0042C
	.long 0xC00426,0xC00426,0xC00426,0xC00426,0xC00426
	.long 0xC00426,0xC00426,0xC00426,0xC00432
	.long vblank			/* the end of the picture */
	.long line			/* a line */
	.long 0xC00426,0xC00426,0xC00426,0xC00426,0xC00426
	.org 0x100
	.ascii "NEO-GEO"
	.byte 2
	.word 0x9999			/* a number no game has */
	.long 0x80000,0x10FE00
	.word 0
	.byte 2,0			/* the game brings its own title page */
	.long dip,dip,dip
	jmp user
	jmp nothing
	jmp nothing
	jmp nothing
	.org 0x182
	.long 0
	.org 0x200
dip:	.ascii "BENCHMARK       "
	.fill 16,1,0xFF
user:	move.w #0x2700,%sr
	move.b %d0,0x300001
	cmp.b #2,0x10FDAE
	beq 1f
	jmp 0xC00444
1:	lea 0x10F300,%sp
	lea _bss,%a0
	lea _ebss,%a1
2:	clr.l (%a0)+
	cmp.l %a0,%a1
	bhi 2b
	lea _data_from,%a0
	lea _data,%a1
	lea _edata,%a2
3:	cmp.l %a1,%a2
	bls 4f
	move.l (%a0)+,(%a1)+
	bra 3b
4:
	jmp main
nothing: rts
vblank:	btst #7,0x10FD80
	bne 1f
	jmp 0xC00438
1:	movem.l %d0-%d2/%a0-%a2,-(%sp)
	jsr vblank_c
	movem.l (%sp)+,%d0-%d2/%a0-%a2
	rte
line:	move.l vec_line,-(%sp)
	rts
	.globl raster,raster_floor
raster:	movem.l %d0/%a0-%a1,-(%sp)
	move.l lineat,%a0
	move.l #0x84010000,%d0
	move.w (%a0)+,%d0
	btst #0,%d0
	bne.s 1f
	move.l %d0,0x3C0000		/* the first column's place, all others follow */
1:	move.w (%a0)+,%d0
	lea 0x3A0000,%a1
	move.b %d0,(%a1,%d0.w)		/* which list of colours */
	move.l %a0,lineat
last:	move.w #2,0x3C000C
	subq.w #1,left_
	bgt 1f
	move.w #0,0x3C0006
1:	movem.l (%sp)+,%d0/%a0-%a1
	rte
raster_floor: movem.l %d0/%a0-%a1,-(%sp)
	move.l lineat,%a0
	move.w (%a0)+,0x401FFE
	move.l %a0,lineat
	bra last
	.bss
	.globl vec_line
	.balign 2
vec_line: .long 0
	.globl left_
left_:	.word 0
	.section .rodata
	.globl datafile
	.balign 2
datafile: .incbin "data.bin"
