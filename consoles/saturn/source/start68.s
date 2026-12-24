| start68.s : where the 68000 begins
	.section .head,"ax"
	.long 0x1F00
	.long _begin
	.rept 62
	.long _hang
	.endr
	.org 0x400
	.globl _begin
_begin:	move.w #0x2700,%sr
	bra sound
_hang:	bra _hang
	.section .note.GNU-stack,""
