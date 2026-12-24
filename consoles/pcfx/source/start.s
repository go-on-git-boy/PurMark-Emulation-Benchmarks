# start.s : start, interrupts and the few lines that have to be quick
	.section .text
	.global _start,_irq_on,_tick,_king_ar,_vdc_ar,_king_tab,_king_n,_king_line,_road_tab,_copy_words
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

# the computer's ROM jumps for each of the 8 interrupts to a place in memory: 0x7FDC for level 8, 4 less for each further one. A jump is put there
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
_irq_on:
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
	movea	0x7F-(8|4),r0,r10	# sources 4 and 5
	out.h	r10,0xE40[r0]
	ldsr	r0,psw
	jmp	[lp]

# first picture chip: the end of the picture, and the lines of the road
vdc_irq:
	addi	-16,sp,sp
	st.w	r10,0[sp]
	st.w	r11,4[sp]
	st.w	r12,8[sp]
	in.h	0x400[r0],r10
	andi	4,r10,r11
	be	1f
	movhi	hi(road_p),r0,r12
	ld.w	lo(road_p)[r12],r11
	mov	7,r10
	out.h	r10,0x400[r0]
	ld.h	0[r11],r10
	out.h	r10,0x404[r0]
	mov	8,r10
	out.h	r10,0x400[r0]
	ld.h	2[r11],r10
	out.h	r10,0x404[r0]
	mov	6,r10
	out.h	r10,0x400[r0]
	ld.h	4[r11],r10
	out.h	r10,0x404[r0]
	addi	6,r11,r11
	st.w	r11,lo(road_p)[r12]
	br	3f
1:	andi	0x20,r10,r0
	be	3f
	movhi	hi(_tick),r0,r12
	ld.w	lo(_tick)[r12],r11
	add	1,r11
	st.w	r11,lo(_tick)[r12]
	movhi	hi(_road_tab),r0,r12
	ld.w	lo(_road_tab)[r12],r11
	movhi	hi(road_p),r0,r12
	st.w	r11,lo(road_p)[r12]
	movhi	hi(_king_tab),r0,r12
	ld.w	lo(_king_tab)[r12],r11
	movhi	hi(king_p),r0,r12
	st.w	r11,lo(king_p)[r12]
	movhi	hi(_king_n),r0,r12
	ld.w	lo(_king_n)[r12],r11
	movhi	hi(king_c),r0,r12
	st.w	r11,lo(king_c)[r12]
	cmp	0,r11
	be	3f
	movea	0x44,r0,r10
	out.h	r10,0x600[r0]
	movhi	hi(_king_line),r0,r12
	ld.w	lo(_king_line)[r12],r11
	out.h	r11,0x604[r0]
	movhi	hi(_king_ar),r0,r12
	ld.w	lo(_king_ar)[r12],r11
	out.h	r11,0x600[r0]
3:	movhi	hi(_vdc_ar),r0,r12
	ld.w	lo(_vdc_ar)[r12],r11
	out.h	r11,0x400[r0]
	ld.w	0[sp],r10
	ld.w	4[sp],r11
	ld.w	8[sp],r12
	addi	16,sp,sp
	reti

# KING: before each line of the ground its own turning
king_irq:
	addi	-20,sp,sp
	st.w	r10,0[sp]
	st.w	r11,4[sp]
	st.w	r12,8[sp]
	st.w	r13,12[sp]
	movhi	hi(king_p),r0,r12
	ld.w	lo(king_p)[r12],r11
	movea	0x38,r0,r10
	ld.h	0[r11],r13
	out.h	r10,0x600[r0]
	out.h	r13,0x604[r0]
	add	1,r10
	ld.h	2[r11],r13
	out.h	r10,0x600[r0]
	out.h	r13,0x604[r0]
	add	1,r10
	ld.h	4[r11],r13
	out.h	r10,0x600[r0]
	out.h	r13,0x604[r0]
	add	1,r10
	ld.h	6[r11],r13
	out.h	r10,0x600[r0]
	out.h	r13,0x604[r0]
	addi	8,r11,r11
	st.w	r11,lo(king_p)[r12]
	movhi	hi(king_c),r0,r12
	ld.w	lo(king_c)[r12],r11
	add	-1,r11
	st.w	r11,lo(king_c)[r12]
	movea	0x44,r0,r10
	out.h	r10,0x600[r0]
	movhi	hi(_king_line),r0,r12
	ld.w	lo(_king_line)[r12],r10
	movhi	hi(_king_n),r0,r12
	ld.w	lo(_king_n)[r12],r13
	add	r13,r10
	sub	r11,r10
	cmp	0,r11
	bne	1f
	movea	0x1FF,r0,r10
1:	out.h	r10,0x604[r0]
	movea	0x40,r0,r10
	out.h	r10,0x600[r0]
	movhi	hi(_king_ctl),r0,r12
	ld.w	lo(_king_ctl)[r12],r11
	out.h	r11,0x604[r0]
	movhi	hi(_king_ar),r0,r12
	ld.w	lo(_king_ar)[r12],r11
	out.h	r11,0x600[r0]
	ld.w	0[sp],r10
	ld.w	4[sp],r11
	ld.w	8[sp],r12
	ld.w	12[sp],r13
	addi	20,sp,sp
	reti

# copy_words(from, count/8, port): 8 words of 16 bits at a time to a picture chip
_copy_words:
	cmp	0,r7
	be	2f
1:	ld.w	0[r6],r10
	ld.w	4[r6],r11
	ld.w	8[r6],r12
	ld.w	12[r6],r13
	out.h	r10,0[r8]
	shr	16,r10
	out.h	r10,0[r8]
	out.h	r11,0[r8]
	shr	16,r11
	out.h	r11,0[r8]
	out.h	r12,0[r8]
	shr	16,r12
	out.h	r12,0[r8]
	out.h	r13,0[r8]
	shr	16,r13
	out.h	r13,0[r8]
	addi	16,r6,r6
	add	-1,r7
	bne	1b
2:	jmp	[lp]

	.section .data
	.align	2
	.global	_king_ctl
_tick:	.long	0
_king_ar: .long	0
_vdc_ar: .long	0
_king_tab: .long none
_king_n: .long	0
_king_line: .long 0
_king_ctl: .long 0
_road_tab: .long none
king_p:	.long	none
king_c:	.long	0
road_p:	.long	none
none:	.long	0,0,0,0
	.section .rodata
	.align	4
	.global	_assets
_assets: .incbin "assets.bin"
