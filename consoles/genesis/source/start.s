| start.s : the head of the cartridge, the interrupts, and the few loops that need every cycle
	.text
	.globl _start
_start:	.long 0xFFFE00,begin
	.rept 26
	.long stop_
	.endr
	.long hint,stop_,vint,stop_
	.rept 32
	.long stop_
	.endr
	| the head: the console and the programs that play it read the first words to know what kind of game it is
	.ascii "SEGA MEGA DRIVE "
	.ascii "FREE    2026.DEC"
	.ascii "GENESIS BENCHMARK                               "
	.ascii "GENESIS BENCHMARK                               "
	.ascii "GM 00000000-01"
	.word 0
	.ascii "J               "
	.long 0,_rom_end-1,0xFF0000,0xFFFFFF
	.ascii "            "
	.ascii "            "
	.ascii "                                        "
	.ascii "U               "
begin:	move.w #0x2700,%sr
	move.b 0xA10001,%d0
	andi.b #15,%d0
	beq.s 1f
	move.l 0x100,0xA14000	| later consoles want the first word of the head here before they show anything
1:	lea _bss,%a0
	lea _bss_end,%a1
2:	clr.l (%a0)+
	cmp.l %a1,%a0
	bcs.s 2b
	jsr main
stop_:	bra.s stop_
vint:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	addq.w #1,tick
	jsr each_picture
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
	| before every line of the road: from which line of its picture it comes
hint:	tst.w hint_on
	beq.s 9f
	bmi.s 1f
	move.l %a0,-(%sp)
	move.l hint_from,%a0
	move.l #0x40000010,0xC00004
	move.w (%a0)+,0xC00000
	move.l %a0,hint_from
	move.l (%sp)+,%a0
9:	rte
1:	cmp.b #0xE0,0xC00008	| one that was left over from the end of the last picture
	bcc.s 9b
	move.l road_,hint_from
	move.w #0x8A00,0xC00004
	neg.w hint_on
	rte
	.globl steps_,call_land,columns,wipe_buf,fits,stand,rays_
fits:	| x, y, lines, what to add
	movem.l %d2-%d3,-(%sp)
	move.w 18(%sp),%d0
	move.w %d0,%d1
	add.w 22(%sp),%d1
	subq.w #1,%d1
	move.w 26(%sp),%d2
	bsr.w room
	bne.s 1f
	moveq #1,%d0
	movem.l (%sp)+,%d2-%d3
	rts
1:	moveq #0,%d0
	movem.l (%sp)+,%d2-%d3
	rts
room:	| d0 first line, d1 last line, d2 what to add; uses d0 d1 d3 a0 a1; equal: there was room
	asr.w #3,%d0
	bpl.s 1f
	moveq #0,%d0
1:	asr.w #3,%d1
	cmp.w #27,%d1
	ble.s 2f
	moveq #27,%d1
2:	sub.w %d0,%d1
	blt.s 9f
	lea bands,%a0
	add.w %d0,%d0
	add.w %d0,%a0
	move.l %a0,%a1
	move.w %d1,-(%sp)
	moveq #0,%d3
3:	move.w (%a0)+,%d0
	add.w %d2,%d0
	or.w %d0,%d3
	dbra %d1,3b
	move.w (%sp)+,%d1
	and.w #0x8080,%d3
	bne.s 8f
4:	add.w %d2,(%a1)+
	dbra %d1,4b
	moveq #0,%d3
8:	rts
9:	moveq #1,%d3
	rts
stand:	| what, sizes, x, y
	movem.l %d2-%d6/%a2-%a3,-(%sp)
	move.l 36(%sp),%a2
	addq.l #2,%a2
	move.w (%a2)+,%d5	| how many tiles high and wide
	move.w %d5,%d6
	lsl.w #3,%d6
	move.w 42(%sp),%d4
	move.w %d6,%d0
	lsr.w #1,%d0
	sub.w %d0,%d4	| the left edge
	cmp.w #320,%d4
	bge.s 9f
	move.w %d4,%d0
	add.w %d6,%d0
	ble.s 9f
	move.w 46(%sp),%d0
	move.w %d0,%d1
	subq.w #1,%d1
	sub.w %d6,%d0
	move.w %d0,%a3
	move.w %d5,%d2
	add.w %d2,%d2
	lsl.w #8,%d2
	addq.w #1,%d2
	cmp.w #4,%d5
	bls.s 1f
	addq.w #1,%d2
1:	bsr.w room
	bne.s 9f
	move.w %a3,%d3
	add.w #128,%d3
	add.w #128,%d4
	move.w 34(%sp),%d2
	add.w (%a2),%d2
	lea pieces-34,%a2
	mulu.w #34,%d5
	add.w %d5,%a2
	move.l free_,%a0
	move.w (%a2)+,%d6
	subq.w #1,%d6
2:	cmp.l #thing_+640,%a0
	bcc.s 8f
	move.w (%a2)+,%d0
	add.w %d4,%d0
	move.w (%a2)+,%d1
	add.w %d3,%d1
	move.w %d1,(%a0)+
	move.b (%a2),(%a0)
	addq.l #2,%a2
	addq.l #2,%a0
	move.w (%a2)+,%d1
	add.w %d2,%d1
	move.w %d1,(%a0)+
	move.w %d0,(%a0)+
	dbra %d6,2b
8:	move.l %a0,free_
9:	movem.l (%sp)+,%d2-%d6/%a2-%a3
	rts
	| a ray for every column of the maze. A distance is in 1/1024 field, a direction in the upper word, 16384 = 1
	| d6 d7 direction, d0 distance to the next line across x, d1 across y, d2 d3 from one to the next, a1 the field, a2 a3 the steps
rays_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 48(%sp),%a6
	move.w 54(%sp),%d5
	subq.w #1,%d5
	move.w %d5,-(%sp)
	move.l (%a6),%d6
	move.l 4(%a6),%d7
	lea inverse,%a5
	lea high,%a4
next_ray:	move.l 24(%a6),%a1
	move.l %d6,%d4
	bmi.s 2f
	swap %d4
	lsr.w #3,%d4
	add.w %d4,%d4
	move.w (%a5,%d4.w),%d2
	move.w 18(%a6),%d0
	move.w #1,%a2
	bra.s 3f
2:	swap %d4
	neg.w %d4
	lsr.w #3,%d4
	add.w %d4,%d4
	move.w (%a5,%d4.w),%d2
	move.w 16(%a6),%d0
	move.w #-1,%a2
3:	mulu.w %d2,%d0
	swap %d0
	cmp.w #32767,%d2	| nearly along the lines: it never meets one
	bne.s 1f
	move.w %d2,%d0
1:	move.l %d7,%d5
	bmi.s 4f
	swap %d5
	lsr.w #3,%d5
	add.w %d5,%d5
	move.w (%a5,%d5.w),%d3
	move.w 22(%a6),%d1
	move.w #16,%a3
	bra.s 5f
4:	swap %d5
	neg.w %d5
	lsr.w #3,%d5
	add.w %d5,%d5
	move.w (%a5,%d5.w),%d3
	move.w 20(%a6),%d1
	move.w #-16,%a3
5:	mulu.w %d3,%d1
	swap %d1
	cmp.w #32767,%d3
	bne.s 1f
	move.w %d3,%d1
1:6:	cmp.w %d1,%d0
	bcc.s 7f
	add.l %a2,%a1
	tst.b (%a1)
	bne.s 8f
	add.w %d2,%d0
	bra.s 6b
7:	add.l %a3,%a1
	tst.b (%a1)
	bne.s 9f
	add.w %d3,%d1
	bra.s 6b
8:	| a wall across x
	cmp.w #16383,%d0
	bls.s 1f
	move.w #16383,%d0
1:	move.l %d7,%d4
	swap %d4
	muls.w %d0,%d4
	swap %d4
	add.w 30(%a6),%d4
	moveq #0,%d1
	bra.s 3f
9:	cmp.w #16383,%d1
	bls.s 2f
	move.w #16383,%d1
2:	move.w %d1,%d0
	move.l %d6,%d4
	swap %d4
	muls.w %d0,%d4
	swap %d4
	add.w 28(%a6),%d4
	moveq #1,%d1
3:	move.l 32(%a6),%a0
	move.w %d0,(%a0)+
	move.l %a0,32(%a6)
	lsr.w #3,%d0
	add.w %d0,%d0
	move.l 36(%a6),%a0
	move.w (%a4,%d0.w),(%a0)+
	move.l %a0,36(%a6)
	moveq #0,%d0
	move.b (%a1),%d0
	subq.w #1,%d0
	add.w %d0,%d0
	add.w %d1,%d0
	tst.w 48(%a6)
	bne.s 4f
	ror.w #6,%d0
	and.w #0xF8,%d4
	add.w %d4,%d4
	add.w %d4,%d4
	bra.s 5f
4:	ror.w #4,%d0
	and.w #0xFC,%d4
	lsl.w #4,%d4
5:	add.w %d4,%d0
	add.l 44(%a6),%d0
	move.l 40(%a6),%a0
	move.l %d0,(%a0)+
	move.l %a0,40(%a6)
	add.l 8(%a6),%d6
	add.l 12(%a6),%d7
	subq.w #1,(%sp)
	bpl next_ray
	addq.l #2,%sp
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
	| the steps along a line of land: from the middle to both sides, each as the difference of two addresses in the drawing
steps_:	movem.l %d2-%d7,-(%sp)
	move.l 28(%sp),%a0
	move.l %a0,%a1
	addq.l #2,%a1
	move.w 34(%sp),%d6
	subq.w #1,%d6
	move.l 36(%sp),%d4
	move.l 40(%sp),%d5
	move.w #0xFF00,%d7
	moveq #0,%d0
	moveq #0,%d1
1:
	.rept 8
	move.l %d1,%d2
	swap %d2
	and.w %d7,%d2
	move.l %d0,%d3
	swap %d3
	add.w %d3,%d2
	move.w %d2,(%a0)+
	neg.w %d2
	move.w %d2,-(%a1)
	add.l %d4,%d0
	add.l %d5,%d1
	.endr
	dbra %d6,1b
	movem.l (%sp)+,%d2-%d7
	rts
call_land:
	movem.l %d2-%d3/%a2-%a3,-(%sp)
	move.l 20(%sp),%a3
	move.l 24(%sp),%a0
	move.l 28(%sp),%a1
	move.l 32(%sp),%a2
	jsr (%a3)
	movem.l (%sp)+,%d2-%d3/%a2-%a3
	rts
columns:
	movem.l %d2-%d4/%a2-%a6,-(%sp)
	move.w 38(%sp),%d2
	move.l 40(%sp),%a4
	move.l 44(%sp),%a3
	move.l 48(%sp),%a6
	move.l 52(%sp),%a5
	subq.w #1,%d2
	moveq #0,%d3
1:	move.w (%a4)+,%d1
	move.l (%a3)+,%a0
	move.l (%a5,%d1.w),%a2
	move.l %a6,%a1
	jsr (%a2)
	addq.l #1,%a6
	addq.w #1,%d3
	andi.w #3,%d3
	bne.s 2f
	lea 508(%a6),%a6
2:	dbra %d2,1b
	movem.l (%sp)+,%d2-%d4/%a2-%a6
	rts
wipe_buf:
	move.l 4(%sp),%a0
	move.w 10(%sp),%d0
	movem.l %d2-%d7/%a2-%a3,-(%sp)
	moveq #0,%d1
	move.w %d0,%d1
	lsl.l #5,%d1
	add.l %d1,%a0
	moveq #0,%d1
	moveq #0,%d2
	moveq #0,%d3
	moveq #0,%d4
	moveq #0,%d5
	moveq #0,%d6
	sub.l %a1,%a1
	sub.l %a2,%a2
	subq.w #1,%d0
1:	movem.l %d1-%d6/%a1-%a2,-(%a0)
	dbra %d0,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a3
	rts
	| products and quotients of 32 bits, which the processor has no command for
	.globl __mulsi3,__divsi3,__udivsi3,__umodsi3,__modsi3
__mulsi3:
	move.w 4(%sp),%d0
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
udiv:	| d0 / d1 : d0, rest d1
	movem.l %d2-%d4,-(%sp)
	moveq #0,%d2
	moveq #31,%d3
1:	add.l %d0,%d0
	addx.l %d2,%d2
	cmp.l %d1,%d2
	bcs.s 2f
	sub.l %d1,%d2
	addq.l #1,%d0
2:	dbra %d3,1b
	move.l %d2,%d1
	movem.l (%sp)+,%d2-%d4
	rts
__udivsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bra.s udiv
__umodsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bsr.w udiv
	move.l %d1,%d0
	rts
__divsi3:
	move.l 4(%sp),%d0
	bpl.s 1f
	neg.l %d0
1:	move.l 8(%sp),%d1
	bpl.s 2f
	neg.l %d1
2:	bsr.w udiv
	move.b 4(%sp),%d1
	eor.b %d1,8(%sp)
	bpl.s 3f
	neg.l %d0
3:	rts
__modsi3:
	move.l 4(%sp),%d0
	bpl.s 1f
	neg.l %d0
1:	move.l 8(%sp),%d1
	bpl.s 2f
	neg.l %d1
2:	bsr.w udiv
	move.l %d1,%d0
	tst.b 4(%sp)
	bpl.s 3f
	neg.l %d0
3:	rts
	.section .data2,"a"
	.globl land1,land2,walls1,walls2,z80_code,z80_end
	.balign 2
land1:	.incbin "land1.bin"
land2:	.incbin "land2.bin"
walls1:	.incbin "walls1.bin"
walls2:	.incbin "walls2.bin"
z80_code: .incbin "build/z80.bin"
z80_end: .balign 2
