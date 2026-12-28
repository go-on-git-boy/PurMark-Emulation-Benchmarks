@ start.s : the disc's start program jumps to the first word, with every interrupt off
	.arm
	.section .start,"ax"
	.globl _start
_start:	b	begin
	.space	0x80-4
	.space	0x14
	.byte	1,0		@ version of what follows: below 24, no other parts wanted
	.space	0x100-0x96
begin:	ldr	r1,=0xE51FF004	@ ldr pc,[pc,#-4]
	ldr	r2,=stop
	mov	r0,#4
1:	stmia	r0!,{r1,r2}	@ words 4..: every kind of trouble stops here
	cmp	r0,#0x1C
	blo	1b
	ldr	r2,=fiq
	mov	r0,#0x1C
	stmia	r0,{r1,r2}
	msr	cpsr_all,#0xD1	@ the fast interrupt has a stack of its own
	ldr	sp,=stack_fiq
	msr	cpsr_all,#0xD3
	ldr	sp,=stack_top
	ldr	r0,=bss_
	ldr	r1,=bss_end
	mov	r2,#0
2:	cmp	r0,r1
	strlo	r2,[r0],#4
	blo	2b
	bl	main
stop:	b	stop
fiq:	stmfd	sp!,{r0-r3,lr}
	bl	tick
	ldmfd	sp!,{r0-r3,lr}
	subs	pc,lr,#4
	.globl	listen
listen:	msr	cpsr_all,#0x93	@ fast interrupts may come
	mov	pc,lr
	.ltorg

	.text
@ dividing: the processor cannot. r0 / r1, rest in r1
	.globl	__aeabi_uidivmod,__aeabi_uidiv,__aeabi_idivmod,__aeabi_idiv
__aeabi_uidiv:
__aeabi_uidivmod:
	mov	r2,r1
	mov	r3,#0
	cmp	r1,#0
	moveq	pc,lr
1:	cmp	r2,r0,lsr #1
	movls	r2,r2,lsl #1
	bls	1b
2:	cmp	r0,r2
	subcs	r0,r0,r2
	adc	r3,r3,r3
	mov	r2,r2,lsr #1
	cmp	r2,r1
	bhs	2b
	mov	r1,r0
	mov	r0,r3
	mov	pc,lr
__aeabi_idiv:
__aeabi_idivmod:
	stmfd	sp!,{r4,lr}
	mov	r4,r0,asr #31
	eor	r3,r4,r1,asr #31
	and	r4,r4,#1
	and	r3,r3,#2
	orr	r4,r4,r3
	cmp	r0,#0
	rsblt	r0,r0,#0
	cmp	r1,#0
	rsblt	r1,r1,#0
	bl	__aeabi_uidivmod
	tst	r4,#2
	rsbne	r0,r0,#0
	tst	r4,#1
	rsbne	r1,r1,#0
	ldmfd	sp!,{r4,pc}

@ many(points in, how many, corners out) : the matrix unit turns points; each start also gives out the answer before
	.globl	many
many:	stmfd	sp!,{r4-r9,lr}
	ldr	r3,=0x03300640
	mov	lr,#2
	ldmia	r0!,{r4-r6}
	stmia	r3,{r4-r6}
	str	lr,[r3,#0x1BC]
3:	subs	r1,r1,#1
	ldmgtia	r0!,{r4-r6}
	stmia	r3,{r4-r6}
	str	lr,[r3,#0x1BC]
	add	r12,r3,#0x20
	ldmia	r12,{r7-r9}
	stmia	r2!,{r7-r9}
	bgt	3b
	ldmfd	sp!,{r4-r9,pc}
	.ltorg
