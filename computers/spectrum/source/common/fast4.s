| fast4.s : the busy parts for a screen of four planes, 320 points wide, 160 bytes a line (Atari ST: the planes a word apart, Amiga: 40 bytes apart)
	.globl spans,rows,el,er
	.text
	.macro CLIP out
	move.w (%a2)+,%d0		| left and right end, either way round
	move.w (%a3)+,%d1
	cmp.w %d1,%d0
	jle 1f
	exg %d0,%d1
1:	tst.w %d0
	jpl 1f
	moveq #0,%d0
1:	cmp.w #319,%d1
	jle 1f
	move.w #319,%d1
1:	cmp.w %d0,%d1
	jlt \out
	moveq #15,%d3			| d2, d3: which points of the first and the last word
	move.w %d0,%d2
	and.w %d3,%d2
	add.w %d2,%d2
	and.w %d1,%d3
	add.w %d3,%d3
	move.w (%a6,%d2.w),%d2
	move.w 32(%a6,%d3.w),%d3
	lsr.w #4,%d0
	lsr.w #4,%d1
	sub.w %d0,%d1			| words after the first
	.endm
| void spans(s16 from,s16 to,u8 colour) : the lines from..to, each from el[] to er[]
spans:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.w 50(%sp),%d6
	move.w 54(%sp),%d7
	sub.w %d6,%d7
	jlt 9f
	lea lmask,%a6
	lea el,%a2
	add.w %d6,%a2
	add.w %d6,%a2
	lea er,%a3
	add.w %d6,%a3
	add.w %d6,%a3
	moveq #0,%d0
	move.b 59(%sp),%d0
	lsl.w #3,%d0
	lea PAT,%a5
	add.w %d0,%a5
	move.w %d6,%d0
	mulu.w #160,%d0
	move.l scr,%a4
	add.l %d0,%a4
	lsr.w #1,%d6
	jcs odd
even:	CLIP 2f
	move.l (%a5),%d4
	move.l 4(%a5),%d5
	jbsr one
2:	lea 160(%a4),%a4
	subq.w #1,%d7
	jlt 9f
odd:	CLIP 2f
	move.l 2048(%a5),%d4
	move.l 2052(%a5),%d5
	jbsr one
2:	lea 160(%a4),%a4
	subq.w #1,%d7
	jge even
9:	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
lmask:	.word 0xFFFF,0x7FFF,0x3FFF,0x1FFF,0x0FFF,0x07FF,0x03FF,0x01FF,0x00FF,0x007F,0x003F,0x001F,0x000F,0x0007,0x0003,0x0001
rmask:	.word 0x8000,0xC000,0xE000,0xF000,0xF800,0xFC00,0xFE00,0xFF00,0xFF80,0xFFC0,0xFFE0,0xFFF0,0xFFF8,0xFFFC,0xFFFE,0xFFFF
	.if PSTEP-2
| ---- planes 40 bytes apart. d4: planes 0 and 1, d5: 2 and 3
one:	add.w %d0,%d0
	lea (%a4,%d0.w),%a0
	tst.w %d1
	jne 1f
	and.w %d3,%d2
	.macro POINT mask,at,pat
	move.w \at,%d0
	eor.w \pat,%d0
	and.w \mask,%d0
	eor.w %d0,\at
	.endm
	POINT %d2,120(%a0),%d5
	POINT %d2,40(%a0),%d4
	swap %d5
	swap %d4
	POINT %d2,80(%a0),%d5
	POINT %d2,(%a0),%d4
	rts
1:	move.w %d1,%d6			| words between the ends
	add.w %d6,%d6
	neg.w %d6
	add.w %d1,%d1
	lea (%a0,%d1.w),%a1		| the last word
	POINT %d3,120(%a1),%d5
	POINT %d3,40(%a1),%d4
	POINT %d2,120(%a0),%d5
	POINT %d2,40(%a0),%d4
	lea 120(%a1),%a1
	jmp run1+40(%pc,%d6.w)
run1:	.rept 19
	move.w %d5,-(%a1)
	.endr
	lea -80-2(%a1,%d1.w),%a1
	jmp run2+40(%pc,%d6.w)
run2:	.rept 19
	move.w %d4,-(%a1)
	.endr
	swap %d4
	swap %d5
	lea -40-2(%a1,%d1.w),%a1
	POINT %d3,80(%a1),%d5
	POINT %d3,(%a1),%d4
	POINT %d2,80(%a0),%d5
	POINT %d2,(%a0),%d4
	lea 80(%a1),%a1
	jmp run3+40(%pc,%d6.w)
run3:	.rept 19
	move.w %d5,-(%a1)
	.endr
	lea -80-2(%a1,%d1.w),%a1
	jmp run4+40(%pc,%d6.w)
run4:	.rept 19
	move.w %d4,-(%a1)
	.endr
	rts
	.else
| ---- the planes word by word
	.macro POINTS mask
	move.w \mask,%d0
	swap \mask
	move.w %d0,\mask
	move.l (%a0),%d0
	move.l %d0,%d6
	eor.l %d4,%d6
	and.l \mask,%d6
	eor.l %d6,%d0
	move.l %d0,(%a0)+
	move.l (%a0),%d0
	move.l %d0,%d6
	eor.l %d5,%d6
	and.l \mask,%d6
	eor.l %d6,%d0
	move.l %d0,(%a0)+
	.endm
one:	lsl.w #3,%d0
	lea (%a4,%d0.w),%a0
	tst.w %d1
	jne 1f
	and.w %d3,%d2
	POINTS %d2
	rts
1:	cmp.w #-1,%d2
	jne 2f
	move.l %d4,(%a0)+
	move.l %d5,(%a0)+
	jra 3f
2:	POINTS %d2
3:	add.w %d1,%d1
	add.w %d1,%d1
	neg.w %d1
	jmp run+4*20(%pc,%d1.w)
	.rept 1
run:	.rept 19
	move.l %d4,(%a0)+
	move.l %d5,(%a0)+
	.endr
	.endr
	POINTS %d3
	rts
	.endif
| void rows(s16 from,s16 to,u8 colour) : whole lines
rows:	movem.l %d2-%d7/%a2-%a5,-(%sp)
	move.w 46(%sp),%d6
	move.w 50(%sp),%d7
	sub.w %d6,%d7
	jlt 9f
	moveq #0,%d0
	move.b 55(%sp),%d0
	lsl.w #3,%d0
	lea PAT,%a5
	add.w %d0,%a5
	move.w %d6,%d0
	addq.w #1,%d0
	mulu.w #160,%d0
	move.l scr,%a0
	add.l %d0,%a0
	lea 2048(%a5),%a1
	lsr.w #1,%d6
	jcc 2f
	exg %a1,%a5
2:
	.if PSTEP-2
	.irp at,6,4,2,0
	move.w \at(%a5),%d0
	move.w %d0,%d1
	swap %d0
	move.w %d1,%d0
	move.l %d0,%d1
	move.l %d0,%d2
	move.l %d0,%d3
	move.l %d0,%d4
	movem.l %d0-%d4,-(%a0)
	movem.l %d0-%d4,-(%a0)
	.endr
	.else
	move.l (%a5),%d0
	move.l 4(%a5),%d1
	move.l %d0,%d2
	move.l %d1,%d3
	move.l %d0,%d4
	move.l %d1,%d5
	move.l %d0,%a2
	move.l %d1,%a3
	.rept 5
	movem.l %d0-%d5/%a2-%a3,-(%a0)
	.endr
	.endif
	lea 320(%a0),%a0
	exg %a1,%a5
	subq.w #1,%d7
	jge 2b
9:	movem.l (%sp)+,%d2-%d7/%a2-%a5
	rts
	.if PSTEP-2
	.else
| void men_(from,to,rows,words,colour) : figures already in their place within the words
	.globl men_
men_:	move.l 4(%sp),%a0
	move.l 8(%sp),%a1
	movem.l %d2-%d4/%a2,-(%sp)
	move.w 30(%sp),%d3
	move.w 38(%sp),%d4
	and.w #15,%d4
	add.w %d4,%d4
	lea ways,%a2
	add.w (%a2,%d4.w),%a2
	cmp.w #2,34(%sp)
	jhi 3f
	jcs 1f
	subq.w #1,%d3
2:	jsr (%a2)
	jsr (%a2)
	lea 160-16(%a1),%a1
	dbra %d3,2b
	movem.l (%sp)+,%d2-%d4/%a2
	rts
1:	subq.w #1,%d3
5:	jsr (%a2)
	lea 160-8(%a1),%a1
	dbra %d3,5b
	movem.l (%sp)+,%d2-%d4/%a2
	rts
3:	cmp.w #3,34(%sp)
	jne 6f
	subq.w #1,%d3
4:	jsr (%a2)
	jsr (%a2)
	jsr (%a2)
	lea 160-24(%a1),%a1
	dbra %d3,4b
	movem.l (%sp)+,%d2-%d4/%a2
	rts
6:	subq.w #1,%d3
	move.w 34(%sp),%d4
	move.l %a3,-(%sp)
	lsl.w #3,%d4
	move.w #160,%a3
	sub.w %d4,%a3			| the way to the next line
	lsr.w #3,%d4
	swap %d3
	move.w %d4,%d3
	swap %d3
7:	swap %d3
	move.w %d3,%d4
	swap %d3
	subq.w #1,%d4
8:	cmp.w #-1,(%a0)
	jeq 9f
	jsr (%a2)
	dbra %d4,8b
	jra 10f
9:	lea 12(%a0),%a0			| nothing in this word
	addq.l #8,%a1
	dbra %d4,8b
10:	add.l %a3,%a1
	dbra %d3,7b
	move.l (%sp)+,%a3
	movem.l (%sp)+,%d2-%d4/%a2
	rts
ways:	.irp c,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
	.word w\c-ways
	.endr
	.irp c,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
w\c:	move.w (%a0)+,%d0
	move.w (%a0)+,%d1
	.irp k,1,2,4,8
	move.w (%a1),%d2
	and.w %d0,%d2
	or.w (%a0)+,%d2
	.if \c&\k
	or.w %d1,%d2
	.endif
	move.w %d2,(%a1)+
	.endr
	rts
	.endr
	.endif
