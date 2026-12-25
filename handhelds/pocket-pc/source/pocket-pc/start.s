@ start.s : begins with the processor's memory unit switched off. Copies nothing (the whole program is already in memory), clears the memory, starts the game.
	.section .text.entry,"ax"
	.arm
	.global start
start:	msr	cpsr_c,#0xd3
	ldr	sp,=stack_top
	ldr	r0,=bss_start
	ldr	r1,=bss_end
	mov	r2,#0
3:	cmp	r0,r1
	strlo	r2,[r0],#4
	blo	3b
	bl	main
4:	b	4b
	.ltorg
