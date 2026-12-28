@ xform(corners, how many, moved by, out) : the matrix unit turns every corner and puts it into the picture (x*N/z, y*N/z, z). The matrix and N are set already.
@ Each start gives out the answer of the start before. out: x, y (16ths of a picture point), depth, and which sides of the picture the corner is beyond
	.text
	.globl	xform
xform:	stmfd	sp!,{r4-r11,lr}
	ldmia	r2,{r9-r11}
	ldr	r12,=0x03300640
	mov	lr,#3
	ldmia	r0!,{r4-r6}
	add	r4,r4,r9
	add	r5,r5,r10
	add	r6,r6,r11
	stmia	r12,{r4-r6}
	str	lr,[r12,#0x1BC]
1:	cmp	r1,#1
	ldmgtia	r0!,{r4-r6}
	addgt	r4,r4,r9
	addgt	r5,r5,r10
	addgt	r6,r6,r11
	stmgtia	r12,{r4-r6}
	str	lr,[r12,#0x1BC]
	add	r7,r12,#0x20
	ldmia	r7,{r4-r6}
	mov	r7,#0
	cmp	r6,#90
	orrlt	r7,r7,#16
	add	r4,r4,#2560
	add	r5,r5,#1920
	cmp	r4,#0
	orrlt	r7,r7,#1
	cmp	r4,#5120
	orrgt	r7,r7,#2
	cmp	r5,#0
	orrlt	r7,r7,#4
	cmp	r5,#3840
	orrgt	r7,r7,#8
	tst	r7,#15
	beq	2f
	cmp	r4,#0x5000
	movgt	r4,#0x5000
	cmn	r4,#0x3C00
	mvnlt	r4,#0x3C00
	cmp	r5,#0x5000
	movgt	r5,#0x5000
	cmn	r5,#0x3C00
	mvnlt	r5,#0x3C00
2:	stmia	r3!,{r4-r7}
	subs	r1,r1,#1
	bgt	1b
	ldmfd	sp!,{r4-r11,pc}

@ quads(faces, how many, corners, where the next cel goes, bias of the depth) : every face that looks to us and is in the picture becomes a cel in the list of its depth.
@ a face: 4 corner numbers, log2 width and height of its picture, flags, picture, palette, mix, two words that say what the picture is
	.globl	quads
quads:	stmfd	sp!,{r4-r11,lr}
	sub	sp,sp,#24		@ 0 corners, 4 count, 8 bias, 12 width, height, 16 next cel
	str	r2,[sp]
	str	r1,[sp,#4]
	cmp	r1,#0
	ble	9f
	ldr	r4,[sp,#60]
	str	r4,[sp,#8]
	str	r3,[sp,#16]
3:	ldr	r1,[r0]			@ the four numbers
	ldr	r2,[sp]
	and	r3,r1,#255
	add	r4,r2,r3,lsl #4
	and	r3,r1,#0xFF00
	add	r5,r2,r3,lsr #4
	and	r3,r1,#0xFF0000
	add	r6,r2,r3,lsr #12
	mov	r3,r1,lsr #24
	add	r7,r2,r3,lsl #4
	ldr	r8,[r4,#12]
	ldr	r9,[r5,#12]
	ldr	r10,[r6,#12]
	ldr	r11,[r7,#12]
	and	r12,r8,r9
	and	r12,r12,r10
	and	r12,r12,r11
	tst	r12,#15			@ all beyond the same side
	bne	8f
	orr	r12,r8,r9
	orr	r12,r12,r10
	orr	r12,r12,r11
	tst	r12,#16			@ one too near
	bne	8f
	ldmia	r4,{r1,r2,r8}		@ a: x y z
	ldmia	r5,{r3,r4,r9}		@ b
	ldmia	r6,{r5,r6,r10}		@ c
	ldr	r11,[r7,#8]
	ldmia	r7,{r7,r12}		@ d: r7 x, r12 y
	add	r8,r8,r9
	add	r8,r8,r10
	add	r8,r8,r11		@ 4 depths
	sub	r9,r5,r1		@ looks to us: (c-a) x (d-b) < 0
	sub	r10,r12,r4
	mul	r11,r10,r9
	sub	r9,r6,r2
	sub	r10,r7,r3
	mul	lr,r10,r9
	ldr	r9,[r0,#4]		@ bit 16: seen from both sides
	subs	r11,r11,lr
	bmi	4f
	tst	r9,#0x10000
	beq	8f
4:
	ldr	r9,[sp,#8]
	add	r8,r9,r8,asr #5
	cmp	r8,#0
	movlt	r8,#0
	cmp	r8,#2048
	movge	r8,#2048
	subge	r8,r8,#1
	@ now r1 r2 a, r3 r4 b, r7 r12 d, and c again
	ldr	lr,[r0]
	ldr	r5,[sp]
	and	lr,lr,#0xFF0000
	add	r5,r5,lr,lsr #12
	ldmia	r5,{r5,r6}		@ c
	sub	r5,r5,r7		@ g = c-d-(b-a)
	sub	r5,r5,r3
	add	r5,r5,r1
	sub	r6,r6,r12
	sub	r6,r6,r4
	add	r6,r6,r2
	sub	r3,r3,r1		@ h = b-a
	sub	r4,r4,r2
	sub	r7,r7,r1		@ v = d-a
	sub	r12,r12,r2
	ldr	lr,[r0,#4]
	and	r9,lr,#255		@ log width
	mov	lr,lr,lsr #8		@ log height
	and	lr,lr,#255
	rsb	r10,r9,#16
	mov	r3,r3,lsl r10		@ hdx
	mov	r4,r4,lsl r10
	rsb	r11,lr,#12
	mov	r7,r7,lsl r11		@ vdx
	mov	r12,r12,lsl r11
	sub	r10,r10,lr
	mov	r5,r5,lsl r10		@ hddx
	mov	r6,r6,lsl r10
	mov	r1,r1,lsl #12
	mov	r2,r2,lsl #12
	@ cel: flags next src plut x y hdx hdy vdx vdy hddx hddy mix pre0 pre1 -
	ldr	r9,[sp,#16]
	add	r10,r9,#16
	stmia	r10,{r1-r4,r7,r12}
	add	r10,r9,#40
	stmia	r10,{r5,r6}
	add	r10,r0,#8
	ldmia	r10,{r1-r6}		@ flags src plut mix pre0 pre1
	str	r1,[r9]
	str	r2,[r9,#8]
	str	r3,[r9,#12]
	add	r10,r9,#48
	stmia	r10,{r4-r6}
	ldr	r10,=heads
	ldr	r1,[r10,r8,lsl #2]
	str	r1,[r9,#4]
	str	r9,[r10,r8,lsl #2]
	cmp	r1,#0
	ldreq	r10,=tails
	streq	r9,[r10,r8,lsl #2]
	add	r9,r9,#64
	str	r9,[sp,#16]
8:	add	r0,r0,#32
	ldr	r1,[sp,#4]
	subs	r1,r1,#1
	str	r1,[sp,#4]
	bgt	3b
	ldr	r3,[sp,#16]
9:	mov	r0,r3
	add	sp,sp,#24
	ldmfd	sp!,{r4-r11,pc}
	.ltorg

@ unpack(music, sound, how many (a multiple of 4), tables) : IMA ADPCM, first sample in the upper half of a byte, into the 8 bits the sound chip's program takes.
@ tables: 89*16 words (change << 16 | next row * 4), and after them 1024 bytes that squeeze a sample
	.globl	unpack
unpack:	stmfd	sp!,{r4-r11,lr}
	ldr	r8,[sp,#36]		@ where it was: the sample so far, the row of the table * 64
	ldmia	r8,{r4,r5}
	add	r6,r3,#5696		@ squeeze
	ldr	r11,=32767
	.macro	one reg,shift
	add	r8,r5,\reg,lsr #\shift
	ldr	r9,[r3,r8]
	adds	r4,r4,r9,asr #16
	cmp	r4,r11
	movgt	r4,r11
	cmn	r4,#32768
	rsblt	r4,r11,#0
	mov	r5,r9,lsl #16
	mov	r5,r5,lsr #16
	mov	r10,r4,lsl #16
	ldrb	r10,[r6,r10,lsr #22]
	orr	r12,r10,r12,lsl #8
	.endm
1:	ldrb	r7,[r0],#1
	and	r14,r7,#15
	and	r7,r7,#0xF0
	one	r7,2
	mov	r14,r14,lsl #2
	one	r14,0
	ldrb	r7,[r0],#1
	and	r14,r7,#15
	and	r7,r7,#0xF0
	one	r7,2
	mov	r14,r14,lsl #2
	one	r14,0
	str	r12,[r1],#4
	subs	r2,r2,#4
	bgt	1b
	ldr	r8,[sp,#36]
	stmia	r8,{r4,r5}
	ldmfd	sp!,{r4-r11,pc}
	.ltorg
