| substart.s : where the CD unit's processor begins. All of this is our own program, nothing of the unit's system is used
	.text
	.long 0x80000,begin
	.rept 23
	.long none
	.endr
	.long none,clock,none,none,none,none,none
	.rept 32
	.long none
	.endr
begin:	move.w #0x2700,%sr
	lea _bss,%a0
	lea _bss_end,%a1
1:	clr.l (%a0)+
	cmp.l %a1,%a0
	bcs.s 1b
	jsr main
2:	bra.s 2b
clock:	movem.l %d0-%d2/%a0-%a2,-(%sp)
	jsr each
	movem.l (%sp)+,%d0-%d2/%a0-%a2
none:	rte
