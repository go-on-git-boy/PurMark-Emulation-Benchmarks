| start.s : the game's side of the calls into Palm OS. The program is copied to memory by load.s
	.globl _start,ticks_,draw_,sound_,awake_,event_,handle_,leave
	.macro CALL n
	trap #15
	.word \n
	.endm
	.section .start,"ax"
_start:	movem.l %d3-%d7/%a2-%a6,-(%sp)
	move.l %sp,saved
	jbsr pc_main
leave:	move.l saved,%sp
	movem.l (%sp)+,%d3-%d7/%a2-%a6
	rts
	.text
ticks_:	move.l %d2,-(%sp)
	CALL 0xA0F7		| TimGetTicks
	move.l (%sp)+,%d2
	rts
| Palm OS may change D2, gcc wants to have it back: it is kept on the stack.
| gcc hands words over as longs, Palm OS wants them as words
draw_:	move.l %d2,-(%sp)
	move.l %sp,%a0
	move.w 18(%a0),-(%sp)
	move.w 14(%a0),-(%sp)
	move.l 8(%a0),-(%sp)
	CALL 0xA226		| WinDrawBitmap
	addq.l #8,%sp
	move.l (%sp)+,%d2
	rts
sound_:	move.l %d2,-(%sp)
	move.l %sp,%a0
	move.b 19(%a0),-(%sp)
	move.l 12(%a0),-(%sp)
	move.l 8(%a0),-(%sp)
	CALL 0xA233		| SndDoCmd
	lea 10(%sp),%sp
	move.l (%sp)+,%d2
	rts
awake_:	move.l %d2,-(%sp)
	CALL 0xA130		| EvtResetAutoOffTimer
	move.l (%sp)+,%d2
	rts
event_:	move.l %d2,-(%sp)
	move.l %sp,%a0
	move.l 12(%a0),-(%sp)
	move.l 8(%a0),-(%sp)
	CALL 0xA11D		| EvtGetEvent
	addq.l #8,%sp
	move.l (%sp)+,%d2
	rts
handle_:	move.l %d2,-(%sp)
	move.l 8(%sp),-(%sp)
	CALL 0xA0A9		| SysHandleEvent
	addq.l #4,%sp
	move.l (%sp)+,%d2
	rts
	.bss
	.even
saved:	.space 4
