| start_neogeo.s : what the cartridge's program begins with, for the Neo Geo home console (AES), and the two interrupts (the pause between pictures, and a line)
	.section .text.start,"ax"
	.org 0
	.long 0x10F300,0xC00402,0xC00408,0xC0040E,0xC00414,0xC00426,0xC00426,0xC00426,0xC0041A,0xC00420,0xC00426,0xC00426,0xC00426,0xC00426,0xC00426,0xC0042C
	.long 0xC00426,0xC00426,0xC00426,0xC00426,0xC00426
	.long 0xC00426,0xC00426,0xC00426,0xC00432
	.long vblank			| the end of the picture
	.long line			| a line
	.long 0xC00426,0xC00426,0xC00426,0xC00426,0xC00426
	.org 0x100
	.ascii "NEO-GEO"
	.byte 2
	.word 0x9999			| a number no game has
	.long 0x200000,0x10FE00
	.word 0
	.byte 2,0			| the game brings its own title page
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
line:	move.l vec_line,-(%sp)
	rts
vblank:	btst #7,0x10FD80
	bne 1f
	jmp 0xC00438
1:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	jsr vblank_c
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
	.globl raster
raster:	movem.l %d0/%a0,-(%sp)
	move.l lineat,%a0
	move.l linehead,%d0
	move.w (%a0)+,%d0
	move.l %d0,0x3C0000
	move.l %a0,lineat
	move.w #2,0x3C000C
	subq.w #1,left_
	bgt 1f
	move.w #0,0x3C0006
1:	movem.l (%sp)+,%d0/%a0
	rte
| 32 bit product for a processor that only knows 16 times 16
	.globl __mulsi3
__mulsi3: move.w 4(%sp),%d0
	mulu.w 10(%sp),%d0
	move.w 6(%sp),%d1
	mulu.w 8(%sp),%d1
	add.w %d1,%d0
	swap %d0
	clr.w %d0
	move.w 6(%sp),%d1
	mulu.w 10(%sp),%d1
	add.l %d1,%d0
	rts
	.bss
	.balign 4
	.globl vec_line
vec_line: .long 0
