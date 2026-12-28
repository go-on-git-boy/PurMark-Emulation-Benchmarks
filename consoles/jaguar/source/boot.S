/* boot.S: header words of a cartridge without the maker's start block, start, picture interrupt */
	.section .head,"ax"
	.space 0x400,0xff
	.long 0x04040404,start,0
	.space 0x1000-12,0xff
	.balign 0x2000,0xff
start:	move.w #0x2700,%sr
	move.l #0x00070007,0xf0210c
	move.l #0x00070007,0xf1a10c
	move.w #0xffff,0xf0004e
	lea 0x4000,%sp
	lea __bss_start,%a0
	lea __bss_end,%a1
	moveq #0,%d0
1:	move.l %d0,(%a0)+
	cmp.l %a1,%a0
	jcs 1b
	move.l #vbl,0x100
	jsr main
2:	jra 2b
	.globl vbl
vbl:	movem.l %d0-%d2/%a0-%a1,-(%sp)
	jsr tick
	move.w #0x0101,0xf000e0
	move.w #0,0xf000e2
	movem.l (%sp)+,%d0-%d2/%a0-%a1
	rte
	.globl memcpy
memcpy:	move.l 4(%sp),%a0
	move.l 8(%sp),%a1
	move.l 12(%sp),%d0
	move.w %a0,%d1
	or.b 11(%sp),%d1
	btst #0,%d1
	jne 2f
	move.w %d0,%d1
	lsr.w #2,%d0
	jra 4f
3:	move.l (%a1)+,(%a0)+
4:	dbra %d0,3b
	moveq #3,%d0
	and.w %d1,%d0
	jra 2f
1:	move.b (%a1)+,(%a0)+
2:	dbra %d0,1b
	move.l 4(%sp),%d0
	rts
	.globl memset
memset:	move.l 4(%sp),%a0
	move.l 8(%sp),%d1
	move.l 12(%sp),%d0
	jra 2f
1:	move.b %d1,(%a0)+
2:	dbra %d0,1b
	move.l 4(%sp),%d0
	rts
/* 32 bit sums that the compiler asks for; the 68000 has only 16 bit ones */
	.globl __mulsi3,__udivsi3,__umodsi3,__divsi3,__modsi3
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
/* d0 / d1 without sign: answer d0, rest d1 */
udm:	cmp.l #0xffff,%d1
	jhi 3f
	move.l %d2,-(%sp)
	move.w %d1,%d2
	move.l %d0,%d1
	clr.w %d1
	swap %d1
	divu.w %d2,%d1
	move.w %d1,-(%sp)
	move.w %d0,%d1
	divu.w %d2,%d1
	move.w (%sp)+,%d0
	swap %d0
	move.w %d1,%d0
	clr.w %d1
	swap %d1
	move.l (%sp)+,%d2
	rts
3:	movem.l %d2-%d4,-(%sp)
	move.l %d1,%d2
	moveq #0,%d1
	moveq #31,%d3
4:	add.l %d0,%d0
	addx.l %d1,%d1
	cmp.l %d2,%d1
	jcs 5f
	sub.l %d2,%d1
	addq.l #1,%d0
5:	dbra %d3,4b
	movem.l (%sp)+,%d2-%d4
	rts
__udivsi3: move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	jra udm
__umodsi3: move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bsr.w udm
	move.l %d1,%d0
	rts
sdm:	move.l 8(%sp),%d0
	jpl 1f
	neg.l %d0
1:	move.l 12(%sp),%d1
	jpl 2f
	neg.l %d1
2:	bsr.w udm
	rts
__divsi3: move.l 4(%sp),%d0
	move.w 10(%sp),%d1
	ext.l %d1
	cmp.l 8(%sp),%d1
	jne 9f
	divs.w %d1,%d0
	jvs 9f
	ext.l %d0
	rts
9:	bsr.w sdm
	move.b 4(%sp),%d1
	move.b 8(%sp),-(%sp)
	eor.b %d1,(%sp)
	move.b (%sp)+,%d1
	jpl 1f
	neg.l %d0
1:	rts
__modsi3: move.l 4(%sp),%d0
	move.w 10(%sp),%d1
	ext.l %d1
	cmp.l 8(%sp),%d1
	jne 9f
	divs.w %d1,%d0
	jvs 9f
	swap %d0
	ext.l %d0
	rts
9:	bsr.w sdm
	move.l %d1,%d0
	tst.b 4(%sp)
	jpl 1f
	neg.l %d0
1:	rts
	.section .assets,"a"
	.balign 32
	.globl cry_t,sky_img,logo_img,music,music_end
cry_t:	.incbin "cry.bin"
	.balign 32
sky_img: .incbin "sky.bin"
	.balign 8
logo_img: .incbin "logo.bin"
	.balign 8
music:	.incbin "music.bin"
music_end: .long 0
	.globl memcmp
	.text
memcmp:	move.l 4(%sp),%a0
	move.l 8(%sp),%a1
	move.l 12(%sp),%d1
	moveq #0,%d0
	jra 2f
1:	cmpm.b (%a1)+,(%a0)+
	jne 3f
2:	dbra %d1,1b
	rts
3:	moveq #1,%d0
	rts
