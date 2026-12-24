| lib.s : what the compiler needs for products and quotients of 32 bits, for both processors
	.text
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
