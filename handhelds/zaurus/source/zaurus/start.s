@ start.s : the processor begins at address 0. Copies the values, clears the memory, starts the game.
	.section .text.entry,"ax"
	.arm
	.global start
	.global task
@ MAME 0.264 gives a channel of the DMA only the list that begins at address 0. So the first four words are such a list, which leads to the real one, and
@ at the same time four commands of the processor that change nothing that matters (the first one works on r0 to r14 only, or the build stops).
start:	.word	task,4,0,4
1:	msr	cpsr_c,#0xd3
	ldr	sp,=stack_top
	ldr	r0,=data_from
	ldr	r1,=data_start
	ldr	r2,=data_end
2:	cmp	r1,r2
	ldrlo	r3,[r0],#4
	strlo	r3,[r1],#4
	blo	2b
	ldr	r0,=bss_start
	ldr	r1,=bss_end
	mov	r2,#0
3:	cmp	r0,r1
	strlo	r2,[r0],#4
	blo	3b
	bl	main
4:	b	4b
	.ltorg
