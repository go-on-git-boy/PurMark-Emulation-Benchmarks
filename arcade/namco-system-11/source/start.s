# start.s : the first lines, own work: no interrupts, geometry unit on, own stack, memory empty
	.section .text.start,"ax"
	.set noreorder
	.globl _start
_start:	lui $8,0x4000
	mtc0 $8,$12
	nop
	lui $29,0x801f
	ori $29,$29,0xfff0
	lui $8,%hi(_bss)
	addiu $8,$8,%lo(_bss)
	lui $9,%hi(_end)
	addiu $9,$9,%lo(_end)
1:	sw $0,0($8)
	addiu $8,$8,4
	sltu $10,$8,$9
	bne $10,$0,1b
	nop
	jal main
	nop
2:	b 2b
	nop
