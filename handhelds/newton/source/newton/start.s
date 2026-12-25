@ start.s : the processor begins at address 0. Copies the values, clears the memory, starts the game.
	.section .text.entry,"ax"
	.arm
	.global start
start:	b	1f
	b	. 		@ undefined, call, aborts, interrupts: stop here, none should come
	b	.
	b	.
	b	.
	b	.
	b	.
	b	.
	.space	0x1c
	.word	0x7ff000		@ 0x3c: where the emulator looks for the end of the ROM's first part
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
	.text
@ 64 bits divided: result in r0 r1, remainder in r2 r3
	.global __aeabi_uldivmod
	.global __aeabi_ldivmod
__aeabi_uldivmod:
	stmfd	sp!,{r4,lr}
	sub	sp,sp,#16
	add	r4,sp,#8
	str	r4,[sp]
	bl	udiv64
	b	5f
__aeabi_ldivmod:
	stmfd	sp!,{r4,lr}
	sub	sp,sp,#16
	add	r4,sp,#8
	str	r4,[sp]
	bl	ldiv64
5:	ldr	r2,[sp,#8]
	ldr	r3,[sp,#12]
	add	sp,sp,#16
	ldmfd	sp!,{r4,pc}

@ 32 x 32 = 64 multiply out of four small ones, see longmul.h. In: a at [sp,#4], b at [sp,#8] (sum so far at [sp,#12]).
@ Out: low word at [sp,#4], high word at [sp,#8]. Uses no flags.
	.macro	four	signed
	stmfd	sp!,{r0-r6,lr}
	ldr	r0,[sp,#36]
	ldr	r1,[sp,#40]
	mov	r2,r0,lsr #16
	bic	r3,r0,r2,lsl #16
	mov	r4,r1,lsr #16
	bic	r5,r1,r4,lsl #16
	mul	r6,r3,r5		@ low x low
	mul	lr,r4,r3		@ low x high
	mul	r3,r2,r5		@ high x low
	mul	r5,r2,r4		@ high x high
	add	r3,r3,r6,lsr #16
	mov	r2,r3,lsl #16
	add	lr,lr,r2,lsr #16
	mov	r6,r6,lsl #16
	mov	r6,r6,lsr #16
	orr	r6,r6,lr,lsl #16	@ low word
	add	r5,r5,r3,lsr #16
	add	r5,r5,lr,lsr #16	@ high word
	.if	\signed
	and	r2,r1,r0,asr #31
	sub	r5,r5,r2
	and	r2,r0,r1,asr #31
	sub	r5,r5,r2
	.endif
	.endm
	.macro	sum
	ldr	r0,[sp,#44]
	ldr	r1,[sp,#48]
	add	r2,r0,r6
	and	r3,r0,r6
	orr	r4,r0,r6
	bic	r4,r4,r2
	orr	r3,r3,r4
	add	r5,r5,r1
	add	r5,r5,r3,lsr #31
	mov	r6,r2
	.endm
	.macro	give
	str	r6,[sp,#36]
	str	r5,[sp,#40]
	ldmfd	sp!,{r0-r6,pc}
	.endm
	.global	lm_umull,lm_smull,lm_umlal,lm_smlal
lm_umull:	four	0
	give
lm_smull:	four	1
	give
lm_umlal:	four	0
	sum
	give
lm_smlal:	four	1
	sum
	give
