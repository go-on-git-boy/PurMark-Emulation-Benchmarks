@ boot.s : start program for emulators, in place of the console's own (which is not needed and not included): copies the game to its place and starts it
	.text
	.arm
	.global _start
_start:	b	1f
	b	.
	b	.
	b	.
	b	.
	b	.
	b	.
	b	.
1:	mov	r0,#0xd3
	msr	cpsr_c,r0
	adr	r0,game
	mov	r1,#0x0c000000
	ldr	r2,=0x7ff00
2:	ldmia	r0!,{r3-r10}
	stmia	r1!,{r3-r10}
	subs	r2,r2,#32
	bgt	2b
	mov	pc,#0x0c000000
	.ltorg
	.align	8
game:
