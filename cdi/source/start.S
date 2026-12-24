| start.S: start of the program, interrupt, copying loops. SCC68070 (68000 instructions)
	.text
	.globl _start,draw_rows,clear_rect,run_rows,vbl_entry
_start:
	.long 0x00005FF0
	.long begin
begin:
	move.w #0x2700,%sr
	lea 0x00005FF0,%sp
	lea 0x8,%a0			| every vector: stop there
	lea stuck,%a1
	move.w #253,%d0
1:	move.l %a1,(%a0)+
	dbra %d0,1b
	jsr main
stuck:	bra.s stuck
vbl_entry:
	movem.l %d0-%d3/%a0-%a2,-(%sp)
	jsr vbl
	movem.l (%sp)+,%d0-%d3/%a0-%a2
	rte
| draw_rows(data, dest, rows, pitch)
draw_rows:
	movem.l %d2-%d3/%a2,-(%sp)
	move.l 16(%sp),%a0
	move.l 20(%sp),%a1
	move.l 24(%sp),%d2
	move.l 28(%sp),%d3
	subq.w #1,%d2
1:	move.w (%a0)+,%d0
	bmi.s 3f
	move.w (%a0)+,%d1
	bmi.s 2f
	lea (%a1,%d0.w),%a2
	jmp tab(%pc,%d1.w)
tab:	move.w (%a0)+,(%a2)+
	bra.s 1b
	.rept 33
	move.l (%a0)+,(%a2)+
	.endr
	bra.s 1b
2:	move.b %d1,(%a1,%d0.w)
	bra.s 1b
3:	add.l %d3,%a1
	dbra %d2,1b
	movem.l (%sp)+,%d2-%d3/%a2
	rts
| clear_rect(dest, longs per row, rows, pitch)
clear_rect:
	movem.l %d2-%d4,-(%sp)
	move.l 16(%sp),%a0
	move.l 20(%sp),%d1
	move.l 24(%sp),%d2
	move.l 28(%sp),%d3
	move.w %d1,%d4
	lsl.w #2,%d4
	sub.w %d4,%d3
	add.w %d1,%d1
	neg.w %d1
	moveq #0,%d0
	lea cend(%pc,%d1.w),%a1
	subq.w #1,%d2
	jmp (%a1)
	.rept 34
	move.l %d0,(%a0)+
	.endr
cend:	add.w %d3,%a0
	dbra %d2,1f
	movem.l (%sp)+,%d2-%d4
	rts
1:	jmp (%a1)
| run_rows(code, texture starts, dest, rows): each row is a list of copying instructions ending in jmp (a3)
run_rows:
	movem.l %d2-%d3/%a2-%a4,-(%sp)
	move.l 24(%sp),%a2
	move.l 28(%sp),%a4
	move.l 32(%sp),%a1
	move.l 36(%sp),%d2
	subq.w #1,%d2
	lea 2f(%pc),%a3
1:	move.l (%a4)+,%a0
	jmp (%a2)
2:	lea 772(%a2),%a2
	dbra %d2,1b
	movem.l (%sp)+,%d2-%d3/%a2-%a4
	rts
| 32 bit sums the compiler asks for (own, plain 68000)
	.globl __mulsi3,__udivsi3,__umodsi3,__divsi3,__modsi3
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
| d0 / d1 -> d0, rest d1
udiv:	movem.l %d2-%d3,-(%sp)
	cmp.l #0xFFFF,%d1
	bhi.s 2f
	moveq #0,%d2			| divisor of 16 bits: two steps
	swap %d0
	move.w %d0,%d2
	divu.w %d1,%d2			| high part: answer low, rest high
	move.w %d2,%d3
	swap %d0
	move.w %d0,%d2			| rest and the low half
	divu.w %d1,%d2
	move.w %d3,%d0
	swap %d0
	move.w %d2,%d0
	moveq #0,%d1
	swap %d2
	move.w %d2,%d1
	bra.s 3f
2:	move.l %d1,%d3			| long divisor: bit by bit
	move.l %d0,%d1
	clr.w %d1
	swap %d1
	swap %d0
	clr.w %d0
	moveq #15,%d2
1:	add.l %d0,%d0
	addx.l %d1,%d1
	cmp.l %d3,%d1
	bcs.s 4f
	sub.l %d3,%d1
	addq.w #1,%d0
4:	dbra %d2,1b
3:	movem.l (%sp)+,%d2-%d3
	rts
__udivsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bra udiv
__umodsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bsr udiv
	move.l %d1,%d0
	rts
__divsi3:
	move.l 4(%sp),%d0
	bpl.s 1f
	neg.l %d0
1:	move.l 8(%sp),%d1
	bpl.s 2f
	neg.l %d1
2:	bsr udiv
	move.l 4(%sp),%d1
	eor.l %d1,8(%sp)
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
2:	bsr udiv
	move.l %d1,%d0
	tst.l 4(%sp)
	bpl.s 3f
	neg.l %d0
3:	rts
