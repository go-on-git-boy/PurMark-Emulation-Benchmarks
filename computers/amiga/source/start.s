| start.s : begins at 0x400 with everything of the system switched off
	.globl _start,vbl
	.section .start,"ax"
_start:	move.w #0x2700,%sr
	lea stack_end,%sp
	lea _bss_start,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	jcs 1b
	jbsr pc_main
1:	jra 1b
vbl:	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x20,0xDFF09C
	move.w #0x20,0xDFF09C
	jbsr tick_
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte
	.section .stack,"aw",@nobits
	.even
	.space 4096
stack_end:
