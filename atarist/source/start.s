| start.s : a program for TOS (AUTO folder). It takes the whole computer over and never gives it back
	.globl _start,vbl
	.section .start,"ax"
_start:	move.l 4(%sp),%a5		| the base page
	lea stack_end,%sp
	move.l #0,-(%sp)
	move.w #0x20,-(%sp)		| Super
	trap #1
	addq.l #6,%sp
	move.w #0x2700,%sr
	lea stack_end,%sp
	jbsr pc_main
1:	jra 1b
vbl:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	jbsr tick_
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
	.bss
	.even
	.space 4096
stack_end:
