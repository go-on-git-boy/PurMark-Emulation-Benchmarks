! startsh.s : interrupt tables and the start of both SH2s. Lies at 0x06000000 in the 32X's fast memory
	.section .head,"ax"
	.globl _table
_table:	.rept 70
	.long _nothing
	.endr
	.long _picture		! level 12: the picture is over
	.rept 57
	.long _nothing
	.endr
	.org 0x200
	bra master
	nop
	bra slave
	nop
	.align 2
master:	mov.l m_sp,r15
	mov.l regs,r1
1:	mov.l @r1,r0
	tst r0,r0
	bf 1b
	mov.l m_go,r0
	jmp @r0
	nop
slave:	mov.l s_sp,r15
	mov.l regs,r1
2:	mov.l @(4,r1),r0
	tst r0,r0
	bf 2b
	mov.l s_go,r0
	jmp @r0
	nop
	.align 2
m_sp:	.long 0x06040000
s_sp:	.long 0x0603F000
regs:	.long 0x20004020
m_go:	.long _main
s_go:	.long _slave
	.align 2
_nothing: rte
	nop
