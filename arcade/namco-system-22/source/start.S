/* start.S : the start (own work): addresses of interrupts, copies what can change to memory */
	.section .boot,"ax"
	.long 0xE3FFF0,_start
	.rept 27
	.long bad
	.endr
	.long tick,bad,bad
	.rept 224
	.long bad
	.endr
_start:	move.w #0x2700,%sr
	moveq #1,%d0
	movec %d0,%cacr
	lea _from,%a0
	lea _to,%a1
	lea _load,%a2
1:	cmp.l %a1,%a0
	bcc 2f
	move.l (%a2)+,(%a0)+
	bra 1b
2:	lea _end,%a1
3:	cmp.l %a1,%a0
	bcc 4f
	clr.l (%a0)+
	bra 3b
4:	jmp board_main
tick:	movem.l %d0-%d2/%a0-%a1,-(%sp)
	jsr beat
	movem.l (%sp)+,%d0-%d2/%a0-%a1
	rte
bad:	addq.l #1,0xE3FFF4
	bra bad
