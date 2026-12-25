| start68.s : where the sound processor begins
	.section .head,"ax"
	.long 0xF0F000
	.long _begin
	.rept 62
	.long _hang
	.endr
_begin:	move.w #0x2700,%sr
	bra sound
_hang:	bra _hang
	.section .note.GNU-stack,""
