@ start.s : head of a GP32 program (loaded at 0x0C000000 and started there) and what has to happen before main()
	.section .start,"ax"
	.arm
	.global _start
_start:	b	1f
	.word	_start, __textend, __datastart, __bssend, __bssstart, __bssend
	.word	0x44450011,0x44450011,0x01234567,0x12345678,0x23456789,0x34567890,0x45678901,0x56789012
	.word	0x23456789,0x34567890,0x45678901,0x56789012,0x23456789,0x34567890,0x45678901,0x56789012
1:	mrs	r0,cpsr
	bic	r0,r0,#0x1f
	orr	r0,r0,#0xd3		@ supervisor, no interrupts
	msr	cpsr_c,r0
	ldr	sp,=__stack
	mov	r7,#0x3f			@ write the data cache back and empty it: 8 parts of 64 lines
2:	mov	r6,#0xe0
3:	orr	r5,r6,r7,lsl #26
	mcr	p15,0,r5,c7,c14,2
	subs	r6,r6,#0x20
	bpl	3b
	subs	r7,r7,#1
	bpl	2b
	mov	r0,#0
	mcr	p15,0,r0,c7,c10,4
	mrc	p15,0,r1,c1,c0,0		@ caches and page table off while the memory is set up
	bic	r1,r1,#0x1000
	bic	r1,r1,#0x000d
	mcr	p15,0,r1,c1,c0,0
	mcr	p15,0,r0,c7,c7,0
	mcr	p15,0,r0,c8,c7,0
	ldr	r1,=__bssstart
	ldr	r2,=__bssend
4:	str	r0,[r1],#4
	cmp	r1,r2
	blo	4b
	bl	cache
	bl	main
5:	b	5b
	.global	usetable
usetable:	@ r0: page table
	mcr	p15,0,r0,c2,c0,0
	mov	r1,#3
	mcr	p15,0,r1,c3,c0,0
	mov	r0,#0
	mcr	p15,0,r0,c7,c7,0
	mcr	p15,0,r0,c8,c7,0
	mrc	p15,0,r1,c1,c0,0
	orr	r1,r1,#0x1000
	orr	r1,r1,#0x000d
	orr	r1,r1,#0xc0000000		@ processor faster than the bus
	mcr	p15,0,r1,c1,c0,0
	nop
	nop
	bx	lr
