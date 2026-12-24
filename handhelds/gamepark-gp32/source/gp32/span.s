@ span.s : one line of a textured piece: r0 where, r1 how many points, r2 place in the picture, r3 step, then picture (64 x 64) and its 32 colours
	.text
	.arm
	.global span
.macro pt
	and	r6,r8,r2,lsr #20
	and	r7,r9,r2,lsr #10
	orr	r6,r6,r7
	ldrb	r6,[r4,r6]
	add	r2,r2,r3
	ldr	r6,[r5,r6,lsl #2]
	strh	r6,[r0],#2
	.endm
span:	push	{r4-r9}
	ldr	r4,[sp,#24]
	ldr	r5,[sp,#28]
	mov	r9,#63
	mov	r8,r9,lsl #6
	subs	r1,r1,#8
	blt	2f
1:	.rept 8
	pt
	.endr
	subs	r1,r1,#8
	bge	1b
2:	adds	r1,r1,#8
	beq	4f
3:	pt
	subs	r1,r1,#1
	bne	3b
4:	pop	{r4-r9}
	bx	lr
