| The game begins here, at 400, loaded by the disc's start program
	.section .start,"ax"
	.globl _start
_start:	move.w #0x2700,%sr
	lea 0xDFF000,%a5
	move.w #0x7FFF,%d0
	move.w %d0,0x9A(%a5)
	move.w %d0,0x9C(%a5)
	move.w %d0,0x96(%a5)
	lea stack_top,%sp
	lea __bss,%a0
	move.l #__bss_n,%d0
1:	clr.l (%a0)+
	subq.l #1,%d0
	bne.s 1b
	jsr main
2:	bra.s 2b
	.text
	.globl irq_disc,irq_picture,irq_sound,irq_other,fault,twice
fault:	movem.l %d0-%a7,0x300.w		| shows what went wrong, as numbers in memory at 300
	move.l (%sp),0x340.w
	move.l 4(%sp),0x344.w
	move.w #0x0200,0xDFF100
1:	move.w #0xF00,0xDFF180
	bra.s 1b
irq_disc:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	jsr disc_calls
	move.w #0x0008,0xDFF09C
	movem.l (%sp)+,%d0-%d1/%a0-%a1
irq_other:
	rte
irq_picture:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0070,0xDFF09C
	jsr picture_begins
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
irq_sound:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0780,0xDFF09C
	jsr sound_goes_on
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
| twice(from,to): one whole picture of 48000 bytes to the other place
twice:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 48(%sp),%a0
	move.l 52(%sp),%a1
	move.w #999,-(%sp)
1:	movem.l (%a0)+,%d1-%d7/%a2-%a6
	movem.l %d1-%d7/%a2-%a6,(%a1)
	lea 48(%a1),%a1
	subq.w #1,(%sp)
	bpl.s 1b
	addq.l #2,%sp
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| our own multiplication and division of long numbers: the compiler's library has them only for newer processors
	.globl __mulsi3,__udivsi3,__umodsi3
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
| d0 / d1: gives d0, the rest in d1
divide:	movem.l %d2-%d4,-(%sp)
	moveq #0,%d2
	moveq #31,%d3
1:	add.l %d0,%d0
	addx.l %d2,%d2
	cmp.l %d1,%d2
	bcs.s 2f
	sub.l %d1,%d2
	addq.b #1,%d0
2:	dbra %d3,1b
	move.l %d2,%d1
	movem.l (%sp)+,%d2-%d4
	rts
__udivsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bra.s divide
__umodsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	bsr.w divide
	move.l %d1,%d0
	rts
	.globl __divsi3
__divsi3:
	move.l 4(%sp),%d0
	move.l 8(%sp),%d1
	move.l %d0,%a0
	eor.l %d1,%d0			| the sign of the result
	exg %a0,%d0
	tst.l %d0
	bpl.s 1f
	neg.l %d0
1:	tst.l %d1
	bpl.s 2f
	neg.l %d1
2:	move.l %a0,-(%sp)
	bsr.w divide
	tst.l (%sp)+
	bpl.s 3f
	neg.l %d0
3:	rts
