| rom68.s : the sound board's program chip at 600000: put the program and the noises into the memory and go
	.section .head,"ax"
	.long 0x1F00
	.long 0x600010
	.long 0,0
	move.w #0x2700,%sr
	lea 0x600040,%a0
	suba.l %a1,%a1
	move.w #0x7FFF,%d0
1:	move.l (%a0)+,(%a1)+
	dbra %d0,1b
	jmp 0x400
	.section .note.GNU-stack,""
