| start.s : the game at 2C000, unpacked there by cart.s, in supervisor mode. The computer's start files go on with their interrupts and call us 50 times a second
	.globl _start,tick
	.section .start,"ax"
_start:	move.w #0x2700,%sr
	lea stack_end,%sp
	lea _bss_start,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	jcs 1b
	lea link(%pc),%a0	| into the list of the 50 Hz interrupt
	lea poll(%pc),%a1
	move.l %a1,4(%a0)
	moveq #0x1c,%d0
	trap #1
	move.w #0x2000,%sr
	jbsr pc_main
1:	jra 1b
poll:	addq.w #1,tick
	rts
	.even
link:	.long 0,0
	.section .stack,"aw",@nobits
	.even
	.space 4096
stack_end:
