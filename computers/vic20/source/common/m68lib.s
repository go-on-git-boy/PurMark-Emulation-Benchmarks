| m68lib.s : long arithmetic for the plain 68000
	.globl __mulsi3,__divsi3,__udivsi3,__modsi3,__umodsi3,memset,memcpy
	.text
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
| d0 by d1: d0 result, d1 rest
divide:
	movem.l %d2-%d4,-(%sp)
	move.l %d1,%d2
	swap %d2
	tst.w %d2
	jne 3f
	move.w %d1,%d2
	clr.w %d3
	swap %d0
	moveq #0,%d4
	move.w %d0,%d4
	divu.w %d2,%d4
	move.w %d4,%d3
	move.w %d3,%d1
	swap %d1
	swap %d0
	move.w %d0,%d4
	divu.w %d2,%d4
	move.w %d4,%d1
	move.l %d1,%d0
	clr.w %d4
	swap %d4
	move.l %d4,%d1
	movem.l (%sp)+,%d2-%d4
	rts
3:	move.l %d1,%d2
	moveq #0,%d1
	moveq #31,%d3
1:	add.l %d0,%d0
	addx.l %d1,%d1
	cmp.l %d2,%d1
	jcs 2f
	sub.l %d2,%d1
	addq.b #1,%d0
2:	dbra %d3,1b
	movem.l (%sp)+,%d2-%d4
	rts
__udivsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	jra divide
__umodsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	jbsr divide
	move.l %d1,%d0
	rts
sdiv:	| 8(sp) by 12(sp)
	move.l 8(%sp),%d0
	jpl 1f
	neg.l %d0
1:	move.l 12(%sp),%d1
	jpl 2f
	neg.l %d1
2:	jra divide
__divsi3:
	jbsr sdiv
	move.b 4(%sp),%d1
	eor.b %d1,8(%sp)
	jpl 1f
	neg.l %d0
1:	rts
__modsi3:
	jbsr sdiv
	move.l %d1,%d0
	tst.b 4(%sp)
	jpl 1f
	neg.l %d0
1:	rts
memset:
	move.l 4(%sp),%a0
	move.l 8(%sp),%d0
	move.l 12(%sp),%d1
	jra 2f
1:	move.b %d0,(%a0)+
2:	subq.l #1,%d1
	jcc 1b
	move.l 4(%sp),%d0
	rts
memcpy:
	move.l 4(%sp),%a0
	move.l 8(%sp),%a1
	move.l 12(%sp),%d1
	jra 2f
1:	move.b (%a1)+,(%a0)+
2:	subq.l #1,%d1
	jcc 1b
	move.l 4(%sp),%d0
	rts
