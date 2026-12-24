| start.s : begins at 0x40000, called by the boot blocks. The interrupts of the start ROM go on
	.globl _start
	.section .start,"ax"
_start:	lea stack_end,%sp
	lea _bss_start,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	jcs 1b
	jbsr pc_main
1:	jra 1b
	.section .stack,"aw",@nobits
	.even
	.space 8192
stack_end:
