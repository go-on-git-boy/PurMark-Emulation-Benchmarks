@ start.s : both processors begin here. The second one goes to sleep, the first clears the memory and starts the game.
	.section .text.entry,"ax"
	.arm
	.global start
start:	b	1f
1:	mov	r0,#0x60000000
	ldr	r0,[r0]
	and	r0,r0,#255
	cmp	r0,#0x55
	beq	3f
2:	ldr	r1,=0x60007004
	mov	r0,#0x80000000
	str	r0,[r1]
	nop
	nop
	b	2b
3:	msr	cpsr_c,#0xd3
	ldr	sp,=stack_top
	ldr	r0,=bss_start
	ldr	r1,=bss_end
	mov	r2,#0
4:	cmp	r0,r1
	strlo	r2,[r0],#4
	blo	4b
	bl	main
5:	b	5b
	.ltorg
