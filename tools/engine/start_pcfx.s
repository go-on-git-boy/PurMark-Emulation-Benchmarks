# start_pcfx.s : start, interrupts, and the three things that have to be quick
	.section .text
	.global _start,_irq_setup,_irq_on,_irq_off,_lz4,_to_kram,_from_kram
_start:	movhi	0x20,r0,sp
	addi	-16,sp,sp
	ldsr	r0,chcw
	movea	0x8001,r0,r1
	ldsr	r1,chcw
	mov	2,r1
	ldsr	r1,chcw
	movhi	hi(__edata),r0,r10
	movea	lo(__edata),r10,r10
	movhi	hi(__end),r0,r11
	movea	lo(__end),r11,r11
1:	st.w	r0,0[r10]
	addi	4,r10,r10
	cmp	r11,r10
	bl	1b
	movhi	hi(__gp),r0,gp
	movea	lo(__gp),gp,gp
	jal	_main
2:	br	2b

# the start ROM jumps for each of the 8 interrupts to a place in memory: 0x7FDC for level 8, 4 less for each further one. A jump is put there
.macro	vector level,to
	movhi	hi(\to),r0,r10
	movea	lo(\to),r10,r10
	movea	0x7FE0-((\level-7)*4),r0,r11
	sub	r11,r10
	movhi	0x3FF,r0,r12
	movea	-1,r12,r12
	mov	r10,r13
	shr	16,r13
	andi	0x3FF,r13,r13
	movea	0xA800,r0,r12
	or	r12,r13
	st.h	r13,0[r11]
	st.h	r10,2[r11]
.endm
_irq_setup:
	movea	0x7F,r0,r10
	out.h	r10,0xE40[r0]
	movea	(4<<9)|(6<<6),r0,r10	# level 12: first picture chip, 14: KING
	out.h	r10,0xE80[r0]
	out.h	r0,0xEC0[r0]
	vector	12,vdc_irq
	vector	14,king_irq
	ldsr	r0,chcw
	movea	0x8001,r0,r1
	ldsr	r1,chcw
	mov	2,r1
	ldsr	r1,chcw
	movea	0x7F-(8|4),r0,r10
	out.h	r10,0xE40[r0]
	ldsr	r0,psw
	jmp	[lp]
_irq_on:
	stsr	psw,r10
	movea	0x1000,r0,r11	# bit 12: interrupts off
	not	r11,r11
	and	r11,r10
	ldsr	r10,psw
	jmp	[lp]
_irq_off:
	stsr	psw,r10
	ori	0x1000,r10,r10
	ldsr	r10,psw
	jmp	[lp]

.macro	wrap name,to
\name:
	addi	-80,sp,sp
	st.w	r1,0[sp]
	st.w	r2,4[sp]
	st.w	r5,8[sp]
	st.w	r6,12[sp]
	st.w	r7,16[sp]
	st.w	r8,20[sp]
	st.w	r9,24[sp]
	st.w	r10,28[sp]
	st.w	r11,32[sp]
	st.w	r12,36[sp]
	st.w	r13,40[sp]
	st.w	r14,44[sp]
	st.w	r15,48[sp]
	st.w	r16,52[sp]
	st.w	r17,56[sp]
	st.w	r18,60[sp]
	st.w	r19,64[sp]
	st.w	r30,68[sp]
	st.w	r31,72[sp]
	jal	\to
	ld.w	0[sp],r1
	ld.w	4[sp],r2
	ld.w	8[sp],r5
	ld.w	12[sp],r6
	ld.w	16[sp],r7
	ld.w	20[sp],r8
	ld.w	24[sp],r9
	ld.w	28[sp],r10
	ld.w	32[sp],r11
	ld.w	36[sp],r12
	ld.w	40[sp],r13
	ld.w	44[sp],r14
	ld.w	48[sp],r15
	ld.w	52[sp],r16
	ld.w	56[sp],r17
	ld.w	60[sp],r18
	ld.w	64[sp],r19
	ld.w	68[sp],r30
	ld.w	72[sp],r31
	addi	80,sp,sp
	reti
.endm
	wrap	vdc_irq,_vdc_irq_c
	wrap	king_irq,_king_irq_c

# lz4(from, its end, to, first frame): one LZ4 block of a picture. What it takes from before "to" is the picture before; the two frames lie side by side, so for the first one that is 2 frames further on (122880).
# The maker never lets one copy go from the picture before into this one
_lz4:
1:	ld.b	0[r6],r10
	add	1,r6
	andi	0xFF,r10,r10
	mov	r10,r11
	shr	4,r11
	andi	15,r10,r10
	cmp	15,r11
	bne	3f
2:	ld.b	0[r6],r12
	add	1,r6
	andi	0xFF,r12,r12
	add	r12,r11
	addi	-255,r12,r0
	be	2b
3:	cmp	0,r11
	be	6f
4:	ld.b	0[r6],r12
	add	1,r6
	st.b	r12,0[r8]
	add	1,r8
	add	-1,r11
	bne	4b
6:	cmp	r7,r6
	bnl	99f
	ld.b	0[r6],r13
	ld.b	1[r6],r14
	add	2,r6
	andi	0xFF,r13,r13
	andi	0xFF,r14,r14
	shl	8,r14
	or	r14,r13
	cmp	15,r10
	bne	8f
7:	ld.b	0[r6],r12
	add	1,r6
	andi	0xFF,r12,r12
	add	r12,r10
	addi	-255,r12,r0
	be	7b
8:	add	4,r10
	mov	r8,r14
	sub	r13,r14
	cmp	r9,r14
	bge	9f		# signed: the frames lie low enough for a place 61440 before them to be below 0
	movhi	2,r0,r15
	movea	-8192,r15,r15	# 122880
	add	r15,r14
9:	cmp	4,r13
	blt	30f
	andi	3,r13,r0
	bne	40f
	# a whole number of words back: by words
11:	andi	3,r8,r0
	be	12f
	ld.b	0[r14],r15
	add	1,r14
	st.b	r15,0[r8]
	add	1,r8
	add	-1,r10
	bne	11b
	br	1b
12:	cmp	15,r13		# (cmp takes -16 to 15)
	ble	14f		# four words at a time only if the last of them is not yet one this copy writes
	mov	r10,r15
	shr	4,r15
	be	14f
13:	ld.w	0[r14],r16
	ld.w	4[r14],r17
	ld.w	8[r14],r18
	ld.w	12[r14],r19
	st.w	r16,0[r8]
	st.w	r17,4[r8]
	st.w	r18,8[r8]
	st.w	r19,12[r8]
	addi	16,r14,r14
	addi	16,r8,r8
	add	-1,r15
	bne	13b
	andi	15,r10,r10
14:	cmp	4,r10
	blt	19f
	ld.w	0[r14],r16
	st.w	r16,0[r8]
	add	4,r14
	add	4,r8
	add	-4,r10
	br	14b
19:	cmp	0,r10
	be	1b
	# byte by byte
20:	ld.b	0[r14],r15
	add	1,r14
	st.b	r15,0[r8]
	add	1,r8
	add	-1,r10
	bne	20b
	br	1b
	# 1, 2 or 3 back: a repeated pattern
30:	cmp	3,r13
	be	20b
31:	andi	3,r8,r0
	be	32f
	ld.b	0[r14],r15
	add	1,r14
	st.b	r15,0[r8]
	add	1,r8
	add	-1,r10
	bne	31b
	br	1b
32:	cmp	4,r10
	blt	19b
	cmp	1,r13
	bne	33f
	ld.b	-1[r8],r15
	andi	0xFF,r15,r15
	mov	r15,r16
	shl	8,r16
	or	r16,r15
	br	34f
33:	ld.h	-2[r8],r15
	andi	0xFFFF,r15,r15
34:	mov	r15,r16
	shl	16,r16
	or	r16,r15
35:	st.w	r15,0[r8]
	add	4,r8
	add	-4,r10
	cmp	4,r10
	bge	35b
	mov	r8,r14
	sub	r13,r14
	br	19b
	# not a whole number of words back: whole words put together from two, if far enough back and long enough
40:	cmp	8,r13
	blt	20b
	cmp	12,r10
	blt	20b
41:	andi	3,r8,r0
	be	42f
	ld.b	0[r14],r15
	add	1,r14
	st.b	r15,0[r8]
	add	1,r8
	add	-1,r10
	br	41b
42:	mov	r14,r15
	andi	3,r15,r15
	shl	3,r15		# bits to the right
	movea	32,r0,r19
	sub	r15,r19		# and to the left
	movea	-4,r0,r16
	and	r14,r16
	ld.w	0[r16],r17
43:	ld.w	4[r16],r18
	shr	r15,r17
	mov	r18,r12
	shl	r19,r12
	or	r12,r17
	st.w	r17,0[r8]
	mov	r18,r17
	add	4,r16
	add	4,r8
	add	-4,r10
	cmp	4,r10
	bge	43b
	cmp	0,r10
	be	1b
	mov	r15,r14		# where the last whole word left off
	shr	3,r14
	add	r16,r14
	br	20b
99:	mov	r8,r10
	jmp	[lp]

# to_kram(from, count of 32 bytes): to the KING chip's data port, its place already set. 32 bits at a time: the low 16 go first
_to_kram:
1:	ld.w	0[r6],r10
	ld.w	4[r6],r11
	ld.w	8[r6],r12
	ld.w	12[r6],r13
	ld.w	16[r6],r14
	ld.w	20[r6],r15
	ld.w	24[r6],r16
	ld.w	28[r6],r17
.irp	r,r10,r11,r12,r13,r14,r15,r16,r17
	out.w	\r,0x604[r0]
.endr
	addi	32,r6,r6
	add	-1,r7
	bne	1b
	jmp	[lp]
# from_kram(to, count of 32 bytes)
_from_kram:
1:
.irp	o,0,4,8,12,16,20,24,28
	in.w	0x604[r0],r10
	st.w	r10,\o[r6]
.endr
	addi	32,r6,r6
	add	-1,r7
	bne	1b
	jmp	[lp]
