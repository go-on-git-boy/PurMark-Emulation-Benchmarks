| made by strings.py
	.text
	.globl bent_,wires_end_
| cells: a2 + d2 is the place in the map; the map has the offset of the square, or 0
take:	move.w free_squares,%d4
	bne.s 1f
	moveq #32,%d4		| none left: the square nobody sees
	rts
1:	subq.w #2,%d4
	move.w %d4,free_squares
	move.l %a0,-(%sp)	| the first square of the two may be in there
	lea free_list,%a0
	move.w (%a0,%d4.w),%d4
	lea (%a2,%d2.w),%a5
	move.w %d4,(%a5)
	sub.l #squares,%a5
	move.l names_,%a0
	move.w %a5,(%a0)+
	move.w %d4,(%a0)+
	move.l %a0,names_
	move.l live_end,%a0
	move.w %d4,(%a0)+
	move.w %a5,(%a0)+
	move.l %a0,live_end
	move.l (%sp)+,%a0
	rts
| a line from d0,d1 to d2,d3 (x + 64, y + 32), a6: tables of its kind
askl:	subq.w #8,%d0		| the ends may lie 4 points further than told
	cmp.w #495,%d0
	bhi.s 9f
	addq.w #8,%d0
	subq.w #8,%d2
	cmp.w #495,%d2
	bhi.s 9f
	addq.w #8,%d2
	subq.w #8,%d1
	cmp.w #271,%d1
	bhi.s 9f
	addq.w #8,%d1
	subq.w #8,%d3
	cmp.w #271,%d3
	bhi.s 9f
	addq.w #8,%d3
line:	move.w %d2,%d4
	sub.w %d0,%d4
	bpl.s 1f
	neg.w %d4
1:	move.w %d3,%d6
	sub.w %d1,%d6
	bpl.s 1f
	neg.w %d6
1:	cmp.w %d4,%d6
	bcs flat
	bne.s steep
	tst.w %d6
	bne.s steep
9:	rts
steep:	cmp.w %d1,%d3
	bge.s 1f
	exg %d0,%d2
	exg %d1,%d3
1:	lea nexts(%pc),%a4
	lea squares,%a2
	bsr ready
	bmi 9b
	lsl.w #7,%d4
	add.w %d4,%a2
nexts:	subq.w #1,%d6
	bmi 9b
	move.w %d7,%d2
	add.w %d1,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d7,%d3
	sub.w %d2,%d3
	bpl.s 1f
	move.w %d7,%d2
1:	lsl.w #3,%d3
	moveq #7,%d4
	and.w %d2,%d4
	add.w %d4,%d3
	add.w %d3,%d3
	add.w %d3,%d3
	lsr.w #2,%d2
	and.w #0xFFFE,%d2
	move.l (%a6,%d3.w),%a5
	jmp (%a5)
flat:	exg %d0,%d1		| the same with x and y changed over
	exg %d2,%d3
	cmp.w %d1,%d3
	bge.s 1f
	exg %d0,%d2
	exg %d1,%d3
1:	lea nextf(%pc),%a4
	lea squares,%a2
	bsr ready
	bmi 9b
	add.w %d4,%d4
	add.w %d4,%a2
	lea 544(%a6),%a6
	bsr.s nextf
	lea -544(%a6),%a6
	rts
nextf:	subq.w #1,%d6
	bmi 9b
	move.w %d7,%d2
	add.w %d1,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d7,%d3
	sub.w %d2,%d3
	bpl.s 1f
	move.w %d7,%d2
1:	lsl.w #3,%d3
	moveq #7,%d4
	and.w %d2,%d4
	add.w %d4,%d3
	add.w %d3,%d3
	add.w %d3,%d3
	lsl.w #4,%d2
	and.w #0xFF80,%d2
	move.l (%a6,%d3.w),%a5
	jmp (%a5)
| along d1..d3, aside d0..d2. back: d0 aside * 64 at the first border of squares, d7 the same in whole points, d1 its step for 8 along, d6 how many squares, d4 the first one
ready:	move.w %d2,%d5
	sub.w %d0,%d5
	move.w %d3,%d6
	sub.w %d1,%d6
	add.w %d6,%d6
	lea parts_of,%a5
	muls.w (%a5,%d6.w),%d5	| 8 * 64 / length
	asr.l #6,%d5
	addq.w #4,%d3
	lsr.w #3,%d3
	move.w %d1,%d4
	addq.w #4,%d4
	lsr.w #3,%d4
	move.w %d3,%d6
	sub.w %d4,%d6
	beq.s 8f
	move.w %d4,%d7
	lsl.w #3,%d7
	sub.w %d1,%d7		| -4 to 4
	muls.w %d5,%d7
	asr.w #3,%d7
	lsl.w #6,%d0
	add.w #32,%d0
	add.w %d7,%d0
	move.w %d0,%d7
	lsr.w #6,%d7
	move.w %d5,%d1
	tst.w %d6
	rts
8:	moveq #-1,%d5
	rts
| bent_(x0,y0,x1,y1,x2,y2,kind,fine) : a string that bends towards x1,y1; in 2 pieces, or 4
bent_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 72(%sp),%d0
	bsr kind_
	move.w 50(%sp),%d0
	move.w 54(%sp),%d1
	move.w 58(%sp),%d2
	move.w 62(%sp),%d3
	move.w 66(%sp),%d4
	move.w 70(%sp),%d6
	add.w #64,%d0
	add.w #64,%d2
	add.w #64,%d4
	add.w #32,%d1
	add.w #32,%d3
	add.w #32,%d6
	tst.w 78(%sp)
	beq.s 1f
	bsr curve4
	bra.s 2f
1:	bsr curve
2:	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| kind d0: a6 its tables, a3 the squares
kind_:	lea tables,%a6
	tst.b wire_turn
	beq.s 1f
	addq.w #4,%d0
1:	lsl.w #6,%d0
	add.w %d0,%a6		| 64 * 17 is what one kind has
	lsl.w #4,%d0
	add.w %d0,%a6
	lea slots-32,%a3
	rts
| whisk_(table,x,y,angle,kind) : the seven of a cat. table: 6 numbers for each, seen from the middle of its head
	.globl whisk_
whisk_:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 64(%sp),%d0
	bsr.s kind_
	add.w #64,54(%sp)
	add.w #32,58(%sp)
	moveq #6,%d7
1:	move.w %d7,-(%sp)
	bne.s 2f
	moveq #2,%d0		| the low one is gold
	bsr.s kind_
2:	move.l 50(%sp),%a0
	move.w 56(%sp),%a1	| x
	move.w 60(%sp),%a2	| y
	move.w 64(%sp),%d7
	add.w #150,64(%sp)
	and.w #1023,%d7
	add.w %d7,%d7
	lea sine,%a4
	move.w (%a4,%d7.w),%d7
	asr.w #8,%d7
	asr.w #4,%d7
	move.b (%a0)+,%d0
	ext.w %d0
	add.w %a1,%d0
	move.b (%a0)+,%d1
	ext.w %d1
	add.w %a2,%d1
	move.b (%a0)+,%d2
	ext.w %d2
	add.w %a1,%d2
	move.b (%a0)+,%d3
	ext.w %d3
	add.w %a2,%d3
	sub.w %d7,%d3
	move.b (%a0)+,%d4
	ext.w %d4
	add.w %a1,%d4
	move.b (%a0)+,%d6
	ext.w %d6
	add.w %a2,%d6
	add.w %d7,%d6
	add.w %d7,%d6
	move.l %a0,50(%sp)
	bsr.s curve
	move.w (%sp)+,%d7
	dbra %d7,1b
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| a bent string in two pieces: 0 (d0,d1), 1 (d2,d3), 2 (d4,d6)
curve:
	move.w %d0,%d5		| all three points well inside: nothing more to ask
	subq.w #8,%d5
	move.w %d2,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d4,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	lsr.w #1,%d5
	move.w %d1,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d3,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d6,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	and.w #0xFF00,%d5
	bne.s 5f
	bra two
5:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr askl
	movem.w (%sp)+,%d0-%d3
	bra askl
curve4:
	move.w %d0,%d5		| all three points well inside: nothing more to ask
	subq.w #8,%d5
	move.w %d2,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d4,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	lsr.w #1,%d5
	move.w %d1,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d3,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	move.w %d6,%d7
	subq.w #8,%d7
	or.w %d7,%d5
	and.w #0xFF00,%d5
	bne.s 5f
	bra.s 6f
5:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr askl
	movem.w (%sp)+,%d0-%d3
	bra askl
6:	| cut in the middle: 0, 01, m and m, 12, 2
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d4
	asr.w #1,%d4
	add.w %d3,%d6
	asr.w #1,%d6		| 12
	add.w %d0,%d2
	asr.w #1,%d2
	add.w %d1,%d3
	asr.w #1,%d3		| 01
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d4
	asr.w #1,%d4
	add.w %d3,%d6
	asr.w #1,%d6		| m
	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	bsr.s two
	movem.w (%sp)+,%d0-%d4/%d6
	bra two
two:	move.w %d6,-(%sp)
	move.w %d4,-(%sp)
	add.w %d2,%d2
	add.w %d0,%d2
	add.w %d4,%d2
	asr.w #2,%d2
	add.w %d3,%d3
	add.w %d1,%d3
	add.w %d6,%d3
	asr.w #2,%d3
	move.w %d3,-(%sp)
	move.w %d2,-(%sp)
	bsr line
	movem.w (%sp)+,%d0-%d3
	bra line
| straight_(x0,y0,x1,y1,kind)
	.globl straight_
straight_: movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 64(%sp),%d0
	bsr kind_
	moveq #64,%d0
	move.l %d0,%d2
	moveq #32,%d1
	move.l %d1,%d3
	add.w 50(%sp),%d0
	add.w 54(%sp),%d1
	add.w 58(%sp),%d2
	add.w 62(%sp),%d3
	bsr askl
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| wires_end_() : squares nobody drew into go back to the free ones; back: how many are to be sent
wires_end_: movem.l %d2-%d3/%a2-%a5,-(%sp)
	lea live,%a0
	move.l live_end,%a5
	lea slots-32+4832,%a2
	move.l names_,%a3
	lea free_list,%a4
	move.w free_squares,%d3
	move.b wire_turn,%d1	| the mark of this picture
	not.b %d1
	not.b wire_turn
	moveq #0,%d2		| the last one in use
1:	cmp.l %a0,%a5
	beq.s 4f
	move.l (%a0)+,%d0
	swap %d0
	cmp.b (%a2,%d0.w),%d1
	bne.s 2f
	cmp.w %d2,%d0
	bls.s 1b
	move.w %d0,%d2
	bra.s 1b
2:	move.w %d0,(%a4,%d3.w)
	addq.w #2,%d3
	swap %d0
	move.w %d0,(%a3)+
	clr.w (%a3)+
	lea squares,%a1
	clr.w (%a1,%d0.w)
	move.l -(%a5),-(%a0)	| the last one takes its place in the list
	bra.s 1b
4:	move.l %a5,live_end
	move.l %a3,names_
	move.w %d3,free_squares
	moveq #0,%d0
	move.w %d2,%d0
	lsr.w #5,%d0
	movem.l (%sp)+,%d2-%d3/%a2-%a5
	rts

steelst0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #288,2(%a1)
	ori.w #8960,6(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #18,2(%a1)
	ori.w #560,6(%a1)
	ori.w #12800,10(%a1)
	ori.l #135168,12(%a1)
	ori.w #18,16(%a1)
	ori.w #560,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #288,2(%a1)
	ori.w #8960,6(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #18,16(%a1)
	ori.w #560,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.l #204800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #18,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.l #73728,(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #18,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.w #12800,26(%a1)
	ori.w #528,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.w #12800,26(%a1)
	ori.w #528,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #800,8(%a1)
	ori.w #33,12(%a1)
	ori.l #73728,16(%a1)
	ori.w #8960,22(%a1)
	ori.w #800,26(%a1)
	ori.w #33,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelst1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,2(%a0)
	ori.w #49,6(%a0)
	ori.w #544,10(%a0)
	ori.w #4864,14(%a0)
	ori.l #139264,16(%a0)
	ori.w #49,20(%a0)
	ori.w #544,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #49,10(%a0)
	ori.w #544,14(%a0)
	ori.w #4864,18(%a0)
	ori.l #139264,20(%a0)
	ori.w #49,24(%a0)
	ori.w #544,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #544,18(%a0)
	ori.w #4864,22(%a0)
	ori.l #139264,24(%a0)
	ori.w #49,28(%a0)
	ori.w #544,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #49,18(%a0)
	ori.w #544,22(%a0)
	ori.w #4864,26(%a0)
	ori.l #139264,28(%a0)
	ori.w #49,(%a1)
	ori.w #544,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #49,22(%a0)
	ori.w #544,26(%a0)
	ori.w #4864,30(%a0)
	ori.l #139264,(%a1)
	ori.w #49,4(%a1)
	ori.w #544,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #49,26(%a0)
	ori.w #544,30(%a0)
	ori.w #4864,2(%a1)
	ori.l #139264,4(%a1)
	ori.w #49,8(%a1)
	ori.w #544,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #544,2(%a1)
	ori.w #4864,6(%a1)
	ori.l #139264,8(%a1)
	ori.w #49,12(%a1)
	ori.w #544,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #49,2(%a1)
	ori.w #544,6(%a1)
	ori.w #4864,10(%a1)
	ori.l #139264,12(%a1)
	ori.w #49,16(%a1)
	ori.w #544,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #2,2(%a0)
	ori.w #49,6(%a0)
	ori.w #544,10(%a0)
	ori.l #135936,12(%a0)
	ori.l #3219456,16(%a0)
	ori.w #544,20(%a0)
	ori.w #4864,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #49,10(%a0)
	ori.w #544,14(%a0)
	ori.l #135936,16(%a0)
	ori.l #3219456,20(%a0)
	ori.w #544,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #544,18(%a0)
	ori.l #135936,20(%a0)
	ori.l #3219456,24(%a0)
	ori.w #544,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #49,18(%a0)
	ori.w #544,22(%a0)
	ori.l #135936,24(%a0)
	ori.l #3219456,28(%a0)
	ori.w #544,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #49,22(%a0)
	ori.w #544,26(%a0)
	ori.l #135936,28(%a0)
	ori.l #3219456,(%a1)
	ori.w #544,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #49,26(%a0)
	ori.w #544,30(%a0)
	ori.l #135936,(%a1)
	ori.l #3219456,4(%a1)
	ori.w #544,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #544,2(%a1)
	ori.l #135936,4(%a1)
	ori.l #3219456,8(%a1)
	ori.w #544,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #49,2(%a1)
	ori.w #544,6(%a1)
	ori.l #135936,8(%a1)
	ori.l #3219456,12(%a1)
	ori.w #544,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #2,2(%a0)
	ori.w #561,6(%a0)
	ori.w #4896,10(%a0)
	ori.l #139264,12(%a0)
	ori.w #561,16(%a0)
	ori.w #4896,20(%a0)
	ori.w #8192,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #2,6(%a0)
	ori.w #561,10(%a0)
	ori.w #4896,14(%a0)
	ori.l #139264,16(%a0)
	ori.w #561,20(%a0)
	ori.w #4896,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #561,14(%a0)
	ori.w #4896,18(%a0)
	ori.l #139264,20(%a0)
	ori.w #561,24(%a0)
	ori.w #4896,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #561,18(%a0)
	ori.w #4896,22(%a0)
	ori.l #139264,24(%a0)
	ori.w #561,28(%a0)
	ori.w #4896,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #561,22(%a0)
	ori.w #4896,26(%a0)
	ori.l #139264,28(%a0)
	ori.w #561,(%a1)
	ori.w #4896,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #561,26(%a0)
	ori.w #4896,30(%a0)
	ori.l #139264,(%a1)
	ori.w #561,4(%a1)
	ori.w #4896,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #561,30(%a0)
	ori.w #4896,2(%a1)
	ori.l #139264,4(%a1)
	ori.w #561,8(%a1)
	ori.w #4896,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #561,2(%a1)
	ori.w #4896,6(%a1)
	ori.l #139264,8(%a1)
	ori.w #561,12(%a1)
	ori.w #4896,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,2(%a0)
	ori.w #545,6(%a0)
	ori.l #135936,8(%a0)
	ori.l #3219456,12(%a0)
	ori.w #4640,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,6(%a0)
	ori.w #545,10(%a0)
	ori.l #135936,12(%a0)
	ori.l #3219456,16(%a0)
	ori.w #4640,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,10(%a0)
	ori.w #545,14(%a0)
	ori.l #135936,16(%a0)
	ori.l #3219456,20(%a0)
	ori.w #4640,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,14(%a0)
	ori.w #545,18(%a0)
	ori.l #135936,20(%a0)
	ori.l #3219456,24(%a0)
	ori.w #4640,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,18(%a0)
	ori.w #545,22(%a0)
	ori.l #135936,24(%a0)
	ori.l #3219456,28(%a0)
	ori.w #4640,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,22(%a0)
	ori.w #545,26(%a0)
	ori.l #135936,28(%a0)
	ori.l #3219456,(%a1)
	ori.w #4640,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,26(%a0)
	ori.w #545,30(%a0)
	ori.l #135936,(%a1)
	ori.l #3219456,4(%a1)
	ori.w #4640,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,30(%a0)
	ori.w #545,2(%a1)
	ori.l #135936,4(%a1)
	ori.l #3219456,8(%a1)
	ori.w #4640,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,2(%a0)
	ori.w #4641,6(%a0)
	ori.l #3285760,8(%a0)
	ori.w #4641,12(%a0)
	ori.w #8960,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,6(%a0)
	ori.w #4641,10(%a0)
	ori.l #3285760,12(%a0)
	ori.w #4641,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,10(%a0)
	ori.w #4641,14(%a0)
	ori.l #3285760,16(%a0)
	ori.w #4641,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #50,14(%a0)
	ori.w #4641,18(%a0)
	ori.l #3285760,20(%a0)
	ori.w #4641,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,18(%a0)
	ori.w #4641,22(%a0)
	ori.l #3285760,24(%a0)
	ori.w #4641,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,22(%a0)
	ori.w #4641,26(%a0)
	ori.l #3285760,28(%a0)
	ori.w #4641,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,26(%a0)
	ori.w #4641,30(%a0)
	ori.l #3285760,(%a1)
	ori.w #4641,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #50,30(%a0)
	ori.w #4641,2(%a1)
	ori.l #3285760,4(%a1)
	ori.w #4641,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #562,2(%a0)
	ori.l #135969,4(%a0)
	ori.l #305209344,8(%a0)
	ori.w #8992,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #562,6(%a0)
	ori.l #135969,8(%a0)
	ori.l #305209344,12(%a0)
	ori.w #8992,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #562,10(%a0)
	ori.l #135969,12(%a0)
	ori.l #305209344,16(%a0)
	ori.w #8992,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #562,14(%a0)
	ori.l #135969,16(%a0)
	ori.l #305209344,20(%a0)
	ori.w #8992,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #562,18(%a0)
	ori.l #135969,20(%a0)
	ori.l #305209344,24(%a0)
	ori.w #8992,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #562,22(%a0)
	ori.l #135969,24(%a0)
	ori.l #305209344,28(%a0)
	ori.w #8992,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #562,26(%a0)
	ori.l #135969,28(%a0)
	ori.l #305209344,(%a1)
	ori.w #8992,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #562,30(%a0)
	ori.l #135969,(%a1)
	ori.l #305209344,4(%a1)
	ori.w #8992,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,2(%a0)
	ori.l #305275681,4(%a0)
	ori.w #8993,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,6(%a0)
	ori.l #305275681,8(%a0)
	ori.w #8993,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,10(%a0)
	ori.l #305275681,12(%a0)
	ori.w #8993,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,14(%a0)
	ori.l #305275681,16(%a0)
	ori.w #8993,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,18(%a0)
	ori.l #305275681,20(%a0)
	ori.w #8993,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,22(%a0)
	ori.l #305275681,24(%a0)
	ori.w #8993,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4658,26(%a0)
	ori.l #305275681,28(%a0)
	ori.w #8993,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4658,30(%a0)
	ori.l #305275681,(%a1)
	ori.w #8993,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,(%a0)
	ori.l #589369906,4(%a0)
	ori.w #8993,10(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,4(%a0)
	ori.l #589369906,8(%a0)
	ori.w #8993,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,8(%a0)
	ori.l #589369906,12(%a0)
	ori.w #8993,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,12(%a0)
	ori.l #589369906,16(%a0)
	ori.w #8993,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,16(%a0)
	ori.l #589369906,20(%a0)
	ori.w #8993,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4658,20(%a0)
	ori.l #589369906,24(%a0)
	ori.w #8993,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4658,24(%a0)
	ori.l #589369906,28(%a0)
	ori.w #8993,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4658,28(%a0)
	ori.l #589369906,(%a1)
	ori.w #8993,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4656,(%a0)
	ori.l #589434880,4(%a0)
	ori.l #74290,8(%a0)
	ori.w #801,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4656,4(%a0)
	ori.l #589434880,8(%a0)
	ori.l #74290,12(%a0)
	ori.w #801,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4656,8(%a0)
	ori.l #589434880,12(%a0)
	ori.l #74290,16(%a0)
	ori.w #801,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4656,12(%a0)
	ori.l #589434880,16(%a0)
	ori.l #74290,20(%a0)
	ori.w #801,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4656,16(%a0)
	ori.l #589434880,20(%a0)
	ori.l #74290,24(%a0)
	ori.w #801,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4656,20(%a0)
	ori.l #589434880,24(%a0)
	ori.l #74290,28(%a0)
	ori.w #801,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4656,24(%a0)
	ori.l #589434880,28(%a0)
	ori.l #74290,(%a1)
	ori.w #801,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4656,28(%a0)
	ori.l #589434880,(%a1)
	ori.l #74290,4(%a1)
	ori.w #801,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #9010,4(%a0)
	ori.l #2167296,8(%a0)
	ori.w #9010,14(%a0)
	ori.w #33,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,4(%a0)
	ori.w #9010,8(%a0)
	ori.l #2167296,12(%a0)
	ori.w #9010,18(%a0)
	ori.w #33,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,8(%a0)
	ori.w #9010,12(%a0)
	ori.l #2167296,16(%a0)
	ori.w #9010,22(%a0)
	ori.w #33,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,12(%a0)
	ori.w #9010,16(%a0)
	ori.l #2167296,20(%a0)
	ori.w #9010,26(%a0)
	ori.w #33,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,16(%a0)
	ori.w #9010,20(%a0)
	ori.l #2167296,24(%a0)
	ori.w #9010,30(%a0)
	ori.w #33,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,20(%a0)
	ori.w #9010,24(%a0)
	ori.l #2167296,28(%a0)
	ori.w #9010,2(%a1)
	ori.w #33,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,24(%a0)
	ori.w #9010,28(%a0)
	ori.l #2167296,(%a1)
	ori.w #9010,6(%a1)
	ori.w #33,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,28(%a0)
	ori.w #9010,(%a1)
	ori.l #2167296,4(%a1)
	ori.w #9010,10(%a1)
	ori.w #33,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #9008,4(%a0)
	ori.l #2232320,8(%a0)
	ori.l #74240,12(%a0)
	ori.w #818,18(%a0)
	ori.w #33,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,4(%a0)
	ori.w #9008,8(%a0)
	ori.l #2232320,12(%a0)
	ori.l #74240,16(%a0)
	ori.w #818,22(%a0)
	ori.w #33,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4608,8(%a0)
	ori.w #9008,12(%a0)
	ori.l #2232320,16(%a0)
	ori.l #74240,20(%a0)
	ori.w #818,26(%a0)
	ori.w #33,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,12(%a0)
	ori.w #9008,16(%a0)
	ori.l #2232320,20(%a0)
	ori.l #74240,24(%a0)
	ori.w #818,30(%a0)
	ori.w #33,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,16(%a0)
	ori.w #9008,20(%a0)
	ori.l #2232320,24(%a0)
	ori.l #74240,28(%a0)
	ori.w #818,2(%a1)
	ori.w #33,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,20(%a0)
	ori.w #9008,24(%a0)
	ori.l #2232320,28(%a0)
	ori.l #74240,(%a1)
	ori.w #818,6(%a1)
	ori.w #33,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,24(%a0)
	ori.w #9008,28(%a0)
	ori.l #2232320,(%a1)
	ori.l #74240,4(%a1)
	ori.w #818,10(%a1)
	ori.w #33,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4608,28(%a0)
	ori.w #9008,(%a1)
	ori.l #2232320,4(%a1)
	ori.l #74240,8(%a1)
	ori.w #818,14(%a1)
	ori.w #33,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #8752,4(%a0)
	ori.w #802,8(%a0)
	ori.l #69632,12(%a0)
	ori.w #8752,18(%a0)
	ori.w #802,22(%a0)
	ori.w #1,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4096,4(%a0)
	ori.w #8752,8(%a0)
	ori.w #802,12(%a0)
	ori.l #69632,16(%a0)
	ori.w #8752,22(%a0)
	ori.w #802,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8752,12(%a0)
	ori.w #802,16(%a0)
	ori.l #69632,20(%a0)
	ori.w #8752,26(%a0)
	ori.w #802,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8752,16(%a0)
	ori.w #802,20(%a0)
	ori.l #69632,24(%a0)
	ori.w #8752,30(%a0)
	ori.w #802,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8752,20(%a0)
	ori.w #802,24(%a0)
	ori.l #69632,28(%a0)
	ori.w #8752,2(%a1)
	ori.w #802,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8752,24(%a0)
	ori.w #802,28(%a0)
	ori.l #69632,(%a1)
	ori.w #8752,6(%a1)
	ori.w #802,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8752,28(%a0)
	ori.w #802,(%a1)
	ori.l #69632,4(%a1)
	ori.w #8752,10(%a1)
	ori.w #802,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8752,(%a1)
	ori.w #802,4(%a1)
	ori.l #69632,8(%a1)
	ori.w #8752,14(%a1)
	ori.w #802,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #8704,4(%a0)
	ori.w #816,8(%a0)
	ori.l #2232320,12(%a0)
	ori.l #74240,16(%a0)
	ori.w #816,22(%a0)
	ori.w #34,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #8704,8(%a0)
	ori.w #816,12(%a0)
	ori.l #2232320,16(%a0)
	ori.l #74240,20(%a0)
	ori.w #816,26(%a0)
	ori.w #34,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8704,12(%a0)
	ori.w #816,16(%a0)
	ori.l #2232320,20(%a0)
	ori.l #74240,24(%a0)
	ori.w #816,30(%a0)
	ori.w #34,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8704,16(%a0)
	ori.w #816,20(%a0)
	ori.l #2232320,24(%a0)
	ori.l #74240,28(%a0)
	ori.w #816,2(%a1)
	ori.w #34,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8704,20(%a0)
	ori.w #816,24(%a0)
	ori.l #2232320,28(%a0)
	ori.l #74240,(%a1)
	ori.w #816,6(%a1)
	ori.w #34,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8704,24(%a0)
	ori.w #816,28(%a0)
	ori.l #2232320,(%a1)
	ori.l #74240,4(%a1)
	ori.w #816,10(%a1)
	ori.w #34,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8704,28(%a0)
	ori.w #816,(%a1)
	ori.l #2232320,4(%a1)
	ori.l #74240,8(%a1)
	ori.w #816,14(%a1)
	ori.w #34,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8704,(%a1)
	ori.w #816,4(%a1)
	ori.l #2232320,8(%a1)
	ori.l #74240,12(%a1)
	ori.w #816,18(%a1)
	ori.w #34,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #8704,4(%a0)
	ori.w #816,8(%a0)
	ori.w #34,12(%a0)
	ori.l #69632,16(%a0)
	ori.w #8704,22(%a0)
	ori.w #816,26(%a0)
	ori.w #34,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #8704,8(%a0)
	ori.w #816,12(%a0)
	ori.w #34,16(%a0)
	ori.l #69632,20(%a0)
	ori.w #8704,26(%a0)
	ori.w #816,30(%a0)
	ori.w #34,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8704,12(%a0)
	ori.w #816,16(%a0)
	ori.w #34,20(%a0)
	ori.l #69632,24(%a0)
	ori.w #8704,30(%a0)
	ori.w #816,2(%a1)
	ori.w #34,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8704,16(%a0)
	ori.w #816,20(%a0)
	ori.w #34,24(%a0)
	ori.l #69632,28(%a0)
	ori.w #8704,2(%a1)
	ori.w #816,6(%a1)
	ori.w #34,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8704,20(%a0)
	ori.w #816,24(%a0)
	ori.w #34,28(%a0)
	ori.l #69632,(%a1)
	ori.w #8704,6(%a1)
	ori.w #816,10(%a1)
	ori.w #34,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8704,24(%a0)
	ori.w #816,28(%a0)
	ori.w #34,(%a1)
	ori.l #69632,4(%a1)
	ori.w #8704,10(%a1)
	ori.w #816,14(%a1)
	ori.w #34,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8704,28(%a0)
	ori.w #816,(%a1)
	ori.w #34,4(%a1)
	ori.l #69632,8(%a1)
	ori.w #8704,14(%a1)
	ori.w #816,18(%a1)
	ori.w #34,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelst1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8704,(%a1)
	ori.w #816,4(%a1)
	ori.w #34,8(%a1)
	ori.l #69632,12(%a1)
	ori.w #8704,18(%a1)
	ori.w #816,22(%a1)
	ori.w #34,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #274,2(%a1)
	ori.w #4656,6(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #17,2(%a1)
	ori.w #291,6(%a1)
	ori.w #8976,10(%a1)
	ori.l #200960,12(%a1)
	ori.l #1122304,16(%a1)
	ori.w #291,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #274,2(%a1)
	ori.w #4656,6(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #1122304,16(%a1)
	ori.w #291,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.l #143616,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.l #1122304,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #70144,(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #1122304,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #74496,20(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #561,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.w #8976,26(%a1)
	ori.w #785,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.w #8976,26(%a1)
	ori.w #785,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #561,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #70144,16(%a1)
	ori.w #4656,22(%a1)
	ori.w #561,26(%a1)
	ori.w #49,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thickst1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #33,6(%a0)
	ori.w #305,10(%a0)
	ori.w #4624,14(%a0)
	ori.l #201472,16(%a0)
	ori.l #2170880,20(%a0)
	ori.w #305,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #33,10(%a0)
	ori.w #305,14(%a0)
	ori.w #4624,18(%a0)
	ori.l #201472,20(%a0)
	ori.l #2170880,24(%a0)
	ori.w #305,28(%a0)
	ori.w #4624,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #305,18(%a0)
	ori.w #4624,22(%a0)
	ori.l #201472,24(%a0)
	ori.l #2170880,28(%a0)
	ori.w #305,(%a1)
	ori.w #4624,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #33,18(%a0)
	ori.w #305,22(%a0)
	ori.w #4624,26(%a0)
	ori.l #201472,28(%a0)
	ori.l #2170880,(%a1)
	ori.w #305,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #33,22(%a0)
	ori.w #305,26(%a0)
	ori.w #4624,30(%a0)
	ori.l #201472,(%a1)
	ori.l #2170880,4(%a1)
	ori.w #305,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #33,26(%a0)
	ori.w #305,30(%a0)
	ori.w #4624,2(%a1)
	ori.l #201472,4(%a1)
	ori.l #2170880,8(%a1)
	ori.w #305,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #305,2(%a1)
	ori.w #4624,6(%a1)
	ori.l #201472,8(%a1)
	ori.l #2170880,12(%a1)
	ori.w #305,16(%a1)
	ori.w #4624,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #33,2(%a1)
	ori.w #305,6(%a1)
	ori.w #4624,10(%a1)
	ori.l #201472,12(%a1)
	ori.l #2170880,16(%a1)
	ori.w #305,20(%a1)
	ori.w #4624,24(%a1)
	ori.w #4864,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #33,6(%a0)
	ori.w #305,10(%a0)
	ori.l #201232,12(%a0)
	ori.l #2167552,16(%a0)
	ori.l #19996672,20(%a0)
	ori.w #4624,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #33,10(%a0)
	ori.w #305,14(%a0)
	ori.l #201232,16(%a0)
	ori.l #2167552,20(%a0)
	ori.l #19996672,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #305,18(%a0)
	ori.l #201232,20(%a0)
	ori.l #2167552,24(%a0)
	ori.l #19996672,28(%a0)
	ori.w #4624,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #33,18(%a0)
	ori.w #305,22(%a0)
	ori.l #201232,24(%a0)
	ori.l #2167552,28(%a0)
	ori.l #19996672,(%a1)
	ori.w #4624,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #33,22(%a0)
	ori.w #305,26(%a0)
	ori.l #201232,28(%a0)
	ori.l #2167552,(%a1)
	ori.l #19996672,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #33,26(%a0)
	ori.w #305,30(%a0)
	ori.l #201232,(%a1)
	ori.l #2167552,4(%a1)
	ori.l #19996672,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #305,2(%a1)
	ori.l #201232,4(%a1)
	ori.l #2167552,8(%a1)
	ori.l #19996672,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #33,2(%a1)
	ori.w #305,6(%a1)
	ori.l #201232,8(%a1)
	ori.l #2167552,12(%a1)
	ori.l #19996672,16(%a1)
	ori.w #4624,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #289,6(%a0)
	ori.w #4657,10(%a0)
	ori.l #201488,12(%a0)
	ori.l #18948096,16(%a0)
	ori.w #4657,20(%a0)
	ori.w #4880,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #289,10(%a0)
	ori.w #4657,14(%a0)
	ori.l #201488,16(%a0)
	ori.l #18948096,20(%a0)
	ori.w #4657,24(%a0)
	ori.w #4880,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #289,14(%a0)
	ori.w #4657,18(%a0)
	ori.l #201488,20(%a0)
	ori.l #18948096,24(%a0)
	ori.w #4657,28(%a0)
	ori.w #4880,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #289,18(%a0)
	ori.w #4657,22(%a0)
	ori.l #201488,24(%a0)
	ori.l #18948096,28(%a0)
	ori.w #4657,(%a1)
	ori.w #4880,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #289,22(%a0)
	ori.w #4657,26(%a0)
	ori.l #201488,28(%a0)
	ori.l #18948096,(%a1)
	ori.w #4657,4(%a1)
	ori.w #4880,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #289,26(%a0)
	ori.w #4657,30(%a0)
	ori.l #201488,(%a1)
	ori.l #18948096,4(%a1)
	ori.w #4657,8(%a1)
	ori.w #4880,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #289,30(%a0)
	ori.w #4657,2(%a1)
	ori.l #201488,4(%a1)
	ori.l #18948096,8(%a1)
	ori.w #4657,12(%a1)
	ori.w #4880,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #289,2(%a1)
	ori.w #4657,6(%a1)
	ori.l #201488,8(%a1)
	ori.l #18948096,12(%a1)
	ori.w #4657,16(%a1)
	ori.w #4880,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #305,6(%a0)
	ori.l #201233,8(%a0)
	ori.l #2167552,12(%a0)
	ori.l #288432128,16(%a0)
	ori.w #4624,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #305,10(%a0)
	ori.l #201233,12(%a0)
	ori.l #2167552,16(%a0)
	ori.l #288432128,20(%a0)
	ori.w #4624,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,10(%a0)
	ori.w #305,14(%a0)
	ori.l #201233,16(%a0)
	ori.l #2167552,20(%a0)
	ori.l #288432128,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #305,18(%a0)
	ori.l #201233,20(%a0)
	ori.l #2167552,24(%a0)
	ori.l #288432128,28(%a0)
	ori.w #4624,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #305,22(%a0)
	ori.l #201233,24(%a0)
	ori.l #2167552,28(%a0)
	ori.l #288432128,(%a1)
	ori.w #4624,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #305,26(%a0)
	ori.l #201233,28(%a0)
	ori.l #2167552,(%a1)
	ori.l #288432128,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #305,30(%a0)
	ori.l #201233,(%a1)
	ori.l #2167552,4(%a1)
	ori.l #288432128,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #305,2(%a1)
	ori.l #201233,4(%a1)
	ori.l #2167552,8(%a1)
	ori.l #288432128,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #8960,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #4401,6(%a0)
	ori.l #2298385,8(%a0)
	ori.l #288432896,12(%a0)
	ori.w #4625,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #4401,10(%a0)
	ori.l #2298385,12(%a0)
	ori.l #288432896,16(%a0)
	ori.w #4625,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #4401,14(%a0)
	ori.l #2298385,16(%a0)
	ori.l #288432896,20(%a0)
	ori.w #4625,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #4401,18(%a0)
	ori.l #2298385,20(%a0)
	ori.l #288432896,24(%a0)
	ori.w #4625,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #4401,22(%a0)
	ori.l #2298385,24(%a0)
	ori.l #288432896,28(%a0)
	ori.w #4625,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #4401,26(%a0)
	ori.l #2298385,28(%a0)
	ori.l #288432896,(%a1)
	ori.w #4625,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #4401,30(%a0)
	ori.l #2298385,(%a1)
	ori.l #288432896,4(%a1)
	ori.w #4625,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #4401,2(%a1)
	ori.l #2298385,4(%a1)
	ori.l #288432896,8(%a1)
	ori.w #4625,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #291,2(%a0)
	ori.l #201265,4(%a0)
	ori.l #287380241,8(%a0)
	ori.l #305209344,12(%a0)
	ori.w #8976,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #291,6(%a0)
	ori.l #201265,8(%a0)
	ori.l #287380241,12(%a0)
	ori.l #305209344,16(%a0)
	ori.w #8976,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #291,10(%a0)
	ori.l #201265,12(%a0)
	ori.l #287380241,16(%a0)
	ori.l #305209344,20(%a0)
	ori.w #8976,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #291,14(%a0)
	ori.l #201265,16(%a0)
	ori.l #287380241,20(%a0)
	ori.l #305209344,24(%a0)
	ori.w #8976,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #291,18(%a0)
	ori.l #201265,20(%a0)
	ori.l #287380241,24(%a0)
	ori.l #305209344,28(%a0)
	ori.w #8976,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #291,22(%a0)
	ori.l #201265,24(%a0)
	ori.l #287380241,28(%a0)
	ori.l #305209344,(%a1)
	ori.w #8976,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #291,26(%a0)
	ori.l #201265,28(%a0)
	ori.l #287380241,(%a1)
	ori.l #305209344,4(%a1)
	ori.w #8976,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #291,30(%a0)
	ori.l #201265,(%a1)
	ori.l #287380241,4(%a1)
	ori.l #305209344,8(%a1)
	ori.w #8976,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,2(%a0)
	ori.l #287511089,4(%a0)
	ori.l #305210129,8(%a0)
	ori.w #8977,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,6(%a0)
	ori.l #287511089,8(%a0)
	ori.l #305210129,12(%a0)
	ori.w #8977,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,10(%a0)
	ori.l #287511089,12(%a0)
	ori.l #305210129,16(%a0)
	ori.w #8977,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,14(%a0)
	ori.l #287511089,16(%a0)
	ori.l #305210129,20(%a0)
	ori.w #8977,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,18(%a0)
	ori.l #287511089,20(%a0)
	ori.l #305210129,24(%a0)
	ori.w #8977,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,22(%a0)
	ori.l #287511089,24(%a0)
	ori.l #305210129,28(%a0)
	ori.w #8977,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,26(%a0)
	ori.l #287511089,28(%a0)
	ori.l #305210129,(%a1)
	ori.w #8977,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,30(%a0)
	ori.l #287511089,(%a1)
	ori.l #305210129,4(%a1)
	ori.w #8977,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,(%a0)
	ori.l #305205539,4(%a0)
	ori.l #588321329,8(%a0)
	ori.w #8977,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,4(%a0)
	ori.l #305205539,8(%a0)
	ori.l #588321329,12(%a0)
	ori.w #8977,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,8(%a0)
	ori.l #305205539,12(%a0)
	ori.l #588321329,16(%a0)
	ori.w #8977,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,12(%a0)
	ori.l #305205539,16(%a0)
	ori.l #588321329,20(%a0)
	ori.w #8977,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4387,16(%a0)
	ori.l #305205539,20(%a0)
	ori.l #588321329,24(%a0)
	ori.w #8977,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,20(%a0)
	ori.l #305205539,24(%a0)
	ori.l #588321329,28(%a0)
	ori.w #8977,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,24(%a0)
	ori.l #305205539,28(%a0)
	ori.l #588321329,(%a1)
	ori.w #8977,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4387,28(%a0)
	ori.l #305205539,(%a1)
	ori.l #588321329,4(%a1)
	ori.w #8977,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,(%a0)
	ori.l #305336320,4(%a0)
	ori.l #588321059,8(%a0)
	ori.l #74289,12(%a0)
	ori.w #785,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,4(%a0)
	ori.l #305336320,8(%a0)
	ori.l #588321059,12(%a0)
	ori.l #74289,16(%a0)
	ori.w #785,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,8(%a0)
	ori.l #305336320,12(%a0)
	ori.l #588321059,16(%a0)
	ori.l #74289,20(%a0)
	ori.w #785,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4384,12(%a0)
	ori.l #305336320,16(%a0)
	ori.l #588321059,20(%a0)
	ori.l #74289,24(%a0)
	ori.w #785,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,16(%a0)
	ori.l #305336320,20(%a0)
	ori.l #588321059,24(%a0)
	ori.l #74289,28(%a0)
	ori.w #785,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,20(%a0)
	ori.l #305336320,24(%a0)
	ori.l #588321059,28(%a0)
	ori.l #74289,(%a1)
	ori.w #785,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,24(%a0)
	ori.l #305336320,28(%a0)
	ori.l #588321059,(%a1)
	ori.l #74289,4(%a1)
	ori.w #785,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4384,28(%a0)
	ori.l #305336320,(%a1)
	ori.l #588321059,4(%a1)
	ori.l #74289,8(%a1)
	ori.w #785,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4352,(%a0)
	ori.w #4643,4(%a0)
	ori.l #590418176,8(%a0)
	ori.l #1118755,12(%a0)
	ori.w #9009,18(%a0)
	ori.w #17,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4352,4(%a0)
	ori.w #4643,8(%a0)
	ori.l #590418176,12(%a0)
	ori.l #1118755,16(%a0)
	ori.w #9009,22(%a0)
	ori.w #17,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4352,8(%a0)
	ori.w #4643,12(%a0)
	ori.l #590418176,16(%a0)
	ori.l #1118755,20(%a0)
	ori.w #9009,26(%a0)
	ori.w #17,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,12(%a0)
	ori.w #4643,16(%a0)
	ori.l #590418176,20(%a0)
	ori.l #1118755,24(%a0)
	ori.w #9009,30(%a0)
	ori.w #17,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,16(%a0)
	ori.w #4643,20(%a0)
	ori.l #590418176,24(%a0)
	ori.l #1118755,28(%a0)
	ori.w #9009,2(%a1)
	ori.w #17,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,20(%a0)
	ori.w #4643,24(%a0)
	ori.l #590418176,28(%a0)
	ori.l #1118755,(%a1)
	ori.w #9009,6(%a1)
	ori.w #17,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,24(%a0)
	ori.w #4643,28(%a0)
	ori.l #590418176,(%a1)
	ori.l #1118755,4(%a1)
	ori.w #9009,10(%a1)
	ori.w #17,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,28(%a0)
	ori.w #4643,(%a1)
	ori.l #590418176,4(%a1)
	ori.l #1118755,8(%a1)
	ori.w #9009,14(%a1)
	ori.w #17,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4352,(%a0)
	ori.w #4640,4(%a0)
	ori.l #590548992,8(%a0)
	ori.l #1118464,12(%a0)
	ori.l #74275,16(%a0)
	ori.w #817,22(%a0)
	ori.w #17,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4352,4(%a0)
	ori.w #4640,8(%a0)
	ori.l #590548992,12(%a0)
	ori.l #1118464,16(%a0)
	ori.l #74275,20(%a0)
	ori.w #817,26(%a0)
	ori.w #17,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,8(%a0)
	ori.w #4640,12(%a0)
	ori.l #590548992,16(%a0)
	ori.l #1118464,20(%a0)
	ori.l #74275,24(%a0)
	ori.w #817,30(%a0)
	ori.w #17,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,12(%a0)
	ori.w #4640,16(%a0)
	ori.l #590548992,20(%a0)
	ori.l #1118464,24(%a0)
	ori.l #74275,28(%a0)
	ori.w #817,2(%a1)
	ori.w #17,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,16(%a0)
	ori.w #4640,20(%a0)
	ori.l #590548992,24(%a0)
	ori.l #1118464,28(%a0)
	ori.l #74275,(%a1)
	ori.w #817,6(%a1)
	ori.w #17,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,20(%a0)
	ori.w #4640,24(%a0)
	ori.l #590548992,28(%a0)
	ori.l #1118464,(%a1)
	ori.l #74275,4(%a1)
	ori.w #817,10(%a1)
	ori.w #17,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,24(%a0)
	ori.w #4640,28(%a0)
	ori.l #590548992,(%a1)
	ori.l #1118464,4(%a1)
	ori.l #74275,8(%a1)
	ori.w #817,14(%a1)
	ori.w #17,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4352,28(%a0)
	ori.w #4640,(%a1)
	ori.l #590548992,4(%a1)
	ori.l #1118464,8(%a1)
	ori.l #74275,12(%a1)
	ori.w #817,18(%a1)
	ori.w #17,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #4384,4(%a0)
	ori.w #8755,8(%a0)
	ori.l #51449856,12(%a0)
	ori.l #69920,16(%a0)
	ori.w #8755,22(%a0)
	ori.w #785,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4384,8(%a0)
	ori.w #8755,12(%a0)
	ori.l #51449856,16(%a0)
	ori.l #69920,20(%a0)
	ori.w #8755,26(%a0)
	ori.w #785,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4384,12(%a0)
	ori.w #8755,16(%a0)
	ori.l #51449856,20(%a0)
	ori.l #69920,24(%a0)
	ori.w #8755,30(%a0)
	ori.w #785,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #8755,20(%a0)
	ori.l #51449856,24(%a0)
	ori.l #69920,28(%a0)
	ori.w #8755,2(%a1)
	ori.w #785,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4384,20(%a0)
	ori.w #8755,24(%a0)
	ori.l #51449856,28(%a0)
	ori.l #69920,(%a1)
	ori.w #8755,6(%a1)
	ori.w #785,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4384,24(%a0)
	ori.w #8755,28(%a0)
	ori.l #51449856,(%a1)
	ori.l #69920,4(%a1)
	ori.w #8755,10(%a1)
	ori.w #785,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4384,28(%a0)
	ori.w #8755,(%a1)
	ori.l #51449856,4(%a1)
	ori.l #69920,8(%a1)
	ori.w #8755,14(%a1)
	ori.w #785,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8755,4(%a1)
	ori.l #51449856,8(%a1)
	ori.l #69920,12(%a1)
	ori.w #8755,18(%a1)
	ori.w #785,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #4352,4(%a0)
	ori.w #8736,8(%a0)
	ori.l #53678080,12(%a0)
	ori.l #1118464,16(%a0)
	ori.l #74272,20(%a0)
	ori.w #819,26(%a0)
	ori.w #17,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4352,8(%a0)
	ori.w #8736,12(%a0)
	ori.l #53678080,16(%a0)
	ori.l #1118464,20(%a0)
	ori.l #74272,24(%a0)
	ori.w #819,30(%a0)
	ori.w #17,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4352,12(%a0)
	ori.w #8736,16(%a0)
	ori.l #53678080,20(%a0)
	ori.l #1118464,24(%a0)
	ori.l #74272,28(%a0)
	ori.w #819,2(%a1)
	ori.w #17,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4352,16(%a0)
	ori.w #8736,20(%a0)
	ori.l #53678080,24(%a0)
	ori.l #1118464,28(%a0)
	ori.l #74272,(%a1)
	ori.w #819,6(%a1)
	ori.w #17,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4352,20(%a0)
	ori.w #8736,24(%a0)
	ori.l #53678080,28(%a0)
	ori.l #1118464,(%a1)
	ori.l #74272,4(%a1)
	ori.w #819,10(%a1)
	ori.w #17,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4352,24(%a0)
	ori.w #8736,28(%a0)
	ori.l #53678080,(%a1)
	ori.l #1118464,4(%a1)
	ori.l #74272,8(%a1)
	ori.w #819,14(%a1)
	ori.w #17,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4352,28(%a0)
	ori.w #8736,(%a1)
	ori.l #53678080,4(%a1)
	ori.l #1118464,8(%a1)
	ori.l #74272,12(%a1)
	ori.w #819,18(%a1)
	ori.w #17,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4352,(%a1)
	ori.w #8736,4(%a1)
	ori.l #53678080,8(%a1)
	ori.l #1118464,12(%a1)
	ori.l #74272,16(%a1)
	ori.w #819,22(%a1)
	ori.w #17,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #4352,4(%a0)
	ori.w #8736,8(%a0)
	ori.w #819,12(%a0)
	ori.l #1118208,16(%a0)
	ori.l #69888,20(%a0)
	ori.w #8736,26(%a0)
	ori.w #819,30(%a0)
	ori.w #17,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4352,8(%a0)
	ori.w #8736,12(%a0)
	ori.w #819,16(%a0)
	ori.l #1118208,20(%a0)
	ori.l #69888,24(%a0)
	ori.w #8736,30(%a0)
	ori.w #819,2(%a1)
	ori.w #17,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4352,12(%a0)
	ori.w #8736,16(%a0)
	ori.w #819,20(%a0)
	ori.l #1118208,24(%a0)
	ori.l #69888,28(%a0)
	ori.w #8736,2(%a1)
	ori.w #819,6(%a1)
	ori.w #17,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4352,16(%a0)
	ori.w #8736,20(%a0)
	ori.w #819,24(%a0)
	ori.l #1118208,28(%a0)
	ori.l #69888,(%a1)
	ori.w #8736,6(%a1)
	ori.w #819,10(%a1)
	ori.w #17,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4352,20(%a0)
	ori.w #8736,24(%a0)
	ori.w #819,28(%a0)
	ori.l #1118208,(%a1)
	ori.l #69888,4(%a1)
	ori.w #8736,10(%a1)
	ori.w #819,14(%a1)
	ori.w #17,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4352,24(%a0)
	ori.w #8736,28(%a0)
	ori.w #819,(%a1)
	ori.l #1118208,4(%a1)
	ori.l #69888,8(%a1)
	ori.w #8736,14(%a1)
	ori.w #819,18(%a1)
	ori.w #17,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4352,28(%a0)
	ori.w #8736,(%a1)
	ori.w #819,4(%a1)
	ori.l #1118208,8(%a1)
	ori.l #69888,12(%a1)
	ori.w #8736,18(%a1)
	ori.w #819,22(%a1)
	ori.w #17,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thickst1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4352,(%a1)
	ori.w #8736,4(%a1)
	ori.w #819,8(%a1)
	ori.l #1118208,12(%a1)
	ori.l #69888,16(%a1)
	ori.w #8736,22(%a1)
	ori.w #819,26(%a1)
	ori.w #17,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.w #1110,2(%a1)
	ori.w #22096,6(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #69,2(%a1)
	ori.w #1381,6(%a1)
	ori.w #25920,10(%a1)
	ori.l #345344,12(%a1)
	ori.l #4546560,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	ori.w #24576,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #1110,2(%a1)
	ori.w #22096,6(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #4546560,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #24576,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.l #414720,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.l #4546560,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.l #284160,(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.l #4546560,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #353536,20(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #1620,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.w #25920,26(%a1)
	ori.w #1349,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.w #25920,26(%a1)
	ori.w #1349,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #1620,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #284160,16(%a1)
	ori.w #22096,22(%a1)
	ori.w #1620,26(%a1)
	ori.w #84,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldst1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,2(%a0)
	ori.w #100,6(%a0)
	ori.w #1365,10(%a0)
	ori.w #17984,14(%a0)
	ori.l #349440,16(%a0)
	ori.l #6578176,20(%a0)
	ori.w #1365,24(%a0)
	ori.w #17984,28(%a0)
	ori.w #21760,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #100,10(%a0)
	ori.w #1365,14(%a0)
	ori.w #17984,18(%a0)
	ori.l #349440,20(%a0)
	ori.l #6578176,24(%a0)
	ori.w #1365,28(%a0)
	ori.w #17984,(%a1)
	ori.w #21760,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #100,14(%a0)
	ori.w #1365,18(%a0)
	ori.w #17984,22(%a0)
	ori.l #349440,24(%a0)
	ori.l #6578176,28(%a0)
	ori.w #1365,(%a1)
	ori.w #17984,4(%a1)
	ori.w #21760,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #100,18(%a0)
	ori.w #1365,22(%a0)
	ori.w #17984,26(%a0)
	ori.l #349440,28(%a0)
	ori.l #6578176,(%a1)
	ori.w #1365,4(%a1)
	ori.w #17984,8(%a1)
	ori.w #21760,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #100,22(%a0)
	ori.w #1365,26(%a0)
	ori.w #17984,30(%a0)
	ori.l #349440,(%a1)
	ori.l #6578176,4(%a1)
	ori.w #1365,8(%a1)
	ori.w #17984,12(%a1)
	ori.w #21760,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #100,26(%a0)
	ori.w #1365,30(%a0)
	ori.w #17984,2(%a1)
	ori.l #349440,4(%a1)
	ori.l #6578176,8(%a1)
	ori.w #1365,12(%a1)
	ori.w #17984,16(%a1)
	ori.w #21760,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #100,30(%a0)
	ori.w #1365,2(%a1)
	ori.w #17984,6(%a1)
	ori.l #349440,8(%a1)
	ori.l #6578176,12(%a1)
	ori.w #1365,16(%a1)
	ori.w #17984,20(%a1)
	ori.w #21760,24(%a1)
	ori.w #24576,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #100,2(%a1)
	ori.w #1365,6(%a1)
	ori.w #17984,10(%a1)
	ori.l #349440,12(%a1)
	ori.l #6578176,16(%a1)
	ori.w #1365,20(%a1)
	ori.w #17984,24(%a1)
	ori.w #21760,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,2(%a0)
	ori.w #100,6(%a0)
	ori.w #1365,10(%a0)
	ori.l #345664,12(%a0)
	ori.l #6575360,16(%a0)
	ori.l #89481216,20(%a0)
	ori.w #17984,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #24576,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #100,10(%a0)
	ori.w #1365,14(%a0)
	ori.l #345664,16(%a0)
	ori.l #6575360,20(%a0)
	ori.l #89481216,24(%a0)
	ori.w #17984,28(%a0)
	ori.w #21760,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #100,14(%a0)
	ori.w #1365,18(%a0)
	ori.l #345664,20(%a0)
	ori.l #6575360,24(%a0)
	ori.l #89481216,28(%a0)
	ori.w #17984,(%a1)
	ori.w #21760,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #100,18(%a0)
	ori.w #1365,22(%a0)
	ori.l #345664,24(%a0)
	ori.l #6575360,28(%a0)
	ori.l #89481216,(%a1)
	ori.w #17984,4(%a1)
	ori.w #21760,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #100,22(%a0)
	ori.w #1365,26(%a0)
	ori.l #345664,28(%a0)
	ori.l #6575360,(%a1)
	ori.l #89481216,4(%a1)
	ori.w #17984,8(%a1)
	ori.w #21760,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #100,26(%a0)
	ori.w #1365,30(%a0)
	ori.l #345664,(%a1)
	ori.l #6575360,4(%a1)
	ori.l #89481216,8(%a1)
	ori.w #17984,12(%a1)
	ori.w #21760,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #100,30(%a0)
	ori.w #1365,2(%a1)
	ori.l #345664,4(%a1)
	ori.l #6575360,8(%a1)
	ori.l #89481216,12(%a1)
	ori.w #17984,16(%a1)
	ori.w #21760,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #100,2(%a1)
	ori.w #1365,6(%a1)
	ori.l #345664,8(%a1)
	ori.l #6575360,12(%a1)
	ori.l #89481216,16(%a1)
	ori.w #17984,20(%a1)
	ori.w #21760,24(%a1)
	ori.w #24576,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #5,2(%a0)
	ori.w #1380,6(%a0)
	ori.w #18005,10(%a0)
	ori.l #349504,12(%a0)
	ori.l #90464256,16(%a0)
	ori.w #18005,20(%a0)
	ori.w #21824,24(%a0)
	ori.w #24576,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #1380,10(%a0)
	ori.w #18005,14(%a0)
	ori.l #349504,16(%a0)
	ori.l #90464256,20(%a0)
	ori.w #18005,24(%a0)
	ori.w #21824,28(%a0)
	ori.w #24576,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #1380,14(%a0)
	ori.w #18005,18(%a0)
	ori.l #349504,20(%a0)
	ori.l #90464256,24(%a0)
	ori.w #18005,28(%a0)
	ori.w #21824,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #1380,18(%a0)
	ori.w #18005,22(%a0)
	ori.l #349504,24(%a0)
	ori.l #90464256,28(%a0)
	ori.w #18005,(%a1)
	ori.w #21824,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #1380,22(%a0)
	ori.w #18005,26(%a0)
	ori.l #349504,28(%a0)
	ori.l #90464256,(%a1)
	ori.w #18005,4(%a1)
	ori.w #21824,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #1380,26(%a0)
	ori.w #18005,30(%a0)
	ori.l #349504,(%a1)
	ori.l #90464256,4(%a1)
	ori.w #18005,8(%a1)
	ori.w #21824,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #1380,30(%a0)
	ori.w #18005,2(%a1)
	ori.l #349504,4(%a1)
	ori.l #90464256,8(%a1)
	ori.w #18005,12(%a1)
	ori.w #21824,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #1380,2(%a1)
	ori.w #18005,6(%a1)
	ori.l #349504,8(%a1)
	ori.l #90464256,12(%a1)
	ori.w #18005,16(%a1)
	ori.w #21824,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #101,2(%a0)
	ori.w #1364,6(%a0)
	ori.l #345669,8(%a0)
	ori.l #6575360,12(%a0)
	ori.l #1163223040,16(%a0)
	ori.w #22080,20(%a0)
	ori.w #25856,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #101,6(%a0)
	ori.w #1364,10(%a0)
	ori.l #345669,12(%a0)
	ori.l #6575360,16(%a0)
	ori.l #1163223040,20(%a0)
	ori.w #22080,24(%a0)
	ori.w #25856,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,10(%a0)
	ori.w #1364,14(%a0)
	ori.l #345669,16(%a0)
	ori.l #6575360,20(%a0)
	ori.l #1163223040,24(%a0)
	ori.w #22080,28(%a0)
	ori.w #25856,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,14(%a0)
	ori.w #1364,18(%a0)
	ori.l #345669,20(%a0)
	ori.l #6575360,24(%a0)
	ori.l #1163223040,28(%a0)
	ori.w #22080,(%a1)
	ori.w #25856,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,18(%a0)
	ori.w #1364,22(%a0)
	ori.l #345669,24(%a0)
	ori.l #6575360,28(%a0)
	ori.l #1163223040,(%a1)
	ori.w #22080,4(%a1)
	ori.w #25856,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,22(%a0)
	ori.w #1364,26(%a0)
	ori.l #345669,28(%a0)
	ori.l #6575360,(%a1)
	ori.l #1163223040,4(%a1)
	ori.w #22080,8(%a1)
	ori.w #25856,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,26(%a0)
	ori.w #1364,30(%a0)
	ori.l #345669,(%a1)
	ori.l #6575360,4(%a1)
	ori.l #1163223040,8(%a1)
	ori.w #22080,12(%a1)
	ori.w #25856,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,30(%a0)
	ori.w #1364,2(%a1)
	ori.l #345669,4(%a1)
	ori.l #6575360,8(%a1)
	ori.l #1163223040,12(%a1)
	ori.w #22080,16(%a1)
	ori.w #25856,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #101,2(%a0)
	ori.w #17748,6(%a0)
	ori.l #6641221,8(%a0)
	ori.l #1163158784,12(%a0)
	ori.w #22085,16(%a0)
	ori.w #25856,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #101,6(%a0)
	ori.w #17748,10(%a0)
	ori.l #6641221,12(%a0)
	ori.l #1163158784,16(%a0)
	ori.w #22085,20(%a0)
	ori.w #25856,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #101,10(%a0)
	ori.w #17748,14(%a0)
	ori.l #6641221,16(%a0)
	ori.l #1163158784,20(%a0)
	ori.w #22085,24(%a0)
	ori.w #25856,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,14(%a0)
	ori.w #17748,18(%a0)
	ori.l #6641221,20(%a0)
	ori.l #1163158784,24(%a0)
	ori.w #22085,28(%a0)
	ori.w #25856,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,18(%a0)
	ori.w #17748,22(%a0)
	ori.l #6641221,24(%a0)
	ori.l #1163158784,28(%a0)
	ori.w #22085,(%a1)
	ori.w #25856,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,22(%a0)
	ori.w #17748,26(%a0)
	ori.l #6641221,28(%a0)
	ori.l #1163158784,(%a1)
	ori.w #22085,4(%a1)
	ori.w #25856,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,26(%a0)
	ori.w #17748,30(%a0)
	ori.l #6641221,(%a1)
	ori.l #1163158784,4(%a1)
	ori.w #22085,8(%a1)
	ori.w #25856,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #101,30(%a0)
	ori.w #17748,2(%a1)
	ori.l #6641221,4(%a1)
	ori.l #1163158784,8(%a1)
	ori.w #22085,12(%a1)
	ori.w #25856,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1381,2(%a0)
	ori.l #345684,4(%a0)
	ori.l #1164203333,8(%a0)
	ori.l #1448435712,12(%a0)
	ori.w #25920,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1381,6(%a0)
	ori.l #345684,8(%a0)
	ori.l #1164203333,12(%a0)
	ori.l #1448435712,16(%a0)
	ori.w #25920,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1381,10(%a0)
	ori.l #345684,12(%a0)
	ori.l #1164203333,16(%a0)
	ori.l #1448435712,20(%a0)
	ori.w #25920,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #1381,14(%a0)
	ori.l #345684,16(%a0)
	ori.l #1164203333,20(%a0)
	ori.l #1448435712,24(%a0)
	ori.w #25920,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1381,18(%a0)
	ori.l #345684,20(%a0)
	ori.l #1164203333,24(%a0)
	ori.l #1448435712,28(%a0)
	ori.w #25920,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1381,22(%a0)
	ori.l #345684,24(%a0)
	ori.l #1164203333,28(%a0)
	ori.l #1448435712,(%a1)
	ori.w #25920,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1381,26(%a0)
	ori.l #345684,28(%a0)
	ori.l #1164203333,(%a1)
	ori.l #1448435712,4(%a1)
	ori.w #25920,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #1381,30(%a0)
	ori.l #345684,(%a1)
	ori.l #1164203333,4(%a1)
	ori.l #1448435712,8(%a1)
	ori.w #25920,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,2(%a0)
	ori.l #1164269140,4(%a0)
	ori.l #1448371525,8(%a0)
	ori.w #25925,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,6(%a0)
	ori.l #1164269140,8(%a0)
	ori.l #1448371525,12(%a0)
	ori.w #25925,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,10(%a0)
	ori.l #1164269140,12(%a0)
	ori.l #1448371525,16(%a0)
	ori.w #25925,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,14(%a0)
	ori.l #1164269140,16(%a0)
	ori.l #1448371525,20(%a0)
	ori.w #25925,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,18(%a0)
	ori.l #1164269140,20(%a0)
	ori.l #1448371525,24(%a0)
	ori.w #25925,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,22(%a0)
	ori.l #1164269140,24(%a0)
	ori.l #1448371525,28(%a0)
	ori.w #25925,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,26(%a0)
	ori.l #1164269140,28(%a0)
	ori.l #1448371525,(%a1)
	ori.w #25925,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,30(%a0)
	ori.l #1164269140,(%a1)
	ori.l #1448371525,4(%a1)
	ori.w #25925,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,(%a0)
	ori.l #1448363365,4(%a0)
	ori.l #1699042900,8(%a0)
	ori.w #25925,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,4(%a0)
	ori.l #1448363365,8(%a0)
	ori.l #1699042900,12(%a0)
	ori.w #25925,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,8(%a0)
	ori.l #1448363365,12(%a0)
	ori.l #1699042900,16(%a0)
	ori.w #25925,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,12(%a0)
	ori.l #1448363365,16(%a0)
	ori.l #1699042900,20(%a0)
	ori.w #25925,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17765,16(%a0)
	ori.l #1448363365,20(%a0)
	ori.l #1699042900,24(%a0)
	ori.w #25925,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,20(%a0)
	ori.l #1448363365,24(%a0)
	ori.l #1699042900,28(%a0)
	ori.w #25925,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,24(%a0)
	ori.l #1448363365,28(%a0)
	ori.l #1699042900,(%a1)
	ori.w #25925,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17765,28(%a0)
	ori.l #1448363365,(%a1)
	ori.l #1699042900,4(%a1)
	ori.w #25925,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,(%a0)
	ori.l #1448427520,4(%a0)
	ori.l #1698977125,8(%a0)
	ori.l #353876,12(%a0)
	ori.w #1349,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,4(%a0)
	ori.l #1448427520,8(%a0)
	ori.l #1698977125,12(%a0)
	ori.l #353876,16(%a0)
	ori.w #1349,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,8(%a0)
	ori.l #1448427520,12(%a0)
	ori.l #1698977125,16(%a0)
	ori.l #353876,20(%a0)
	ori.w #1349,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17760,12(%a0)
	ori.l #1448427520,16(%a0)
	ori.l #1698977125,20(%a0)
	ori.l #353876,24(%a0)
	ori.w #1349,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,16(%a0)
	ori.l #1448427520,20(%a0)
	ori.l #1698977125,24(%a0)
	ori.l #353876,28(%a0)
	ori.w #1349,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,20(%a0)
	ori.l #1448427520,24(%a0)
	ori.l #1698977125,28(%a0)
	ori.l #353876,(%a1)
	ori.w #1349,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,24(%a0)
	ori.l #1448427520,28(%a0)
	ori.l #1698977125,(%a1)
	ori.l #353876,4(%a1)
	ori.w #1349,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17760,28(%a0)
	ori.l #1448427520,(%a1)
	ori.l #1698977125,4(%a1)
	ori.l #353876,8(%a1)
	ori.w #1349,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17664,(%a0)
	ori.w #22117,4(%a0)
	ori.l #1700021504,8(%a0)
	ori.l #4544101,12(%a0)
	ori.w #25940,18(%a0)
	ori.w #69,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17664,4(%a0)
	ori.w #22117,8(%a0)
	ori.l #1700021504,12(%a0)
	ori.l #4544101,16(%a0)
	ori.w #25940,22(%a0)
	ori.w #69,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17664,8(%a0)
	ori.w #22117,12(%a0)
	ori.l #1700021504,16(%a0)
	ori.l #4544101,20(%a0)
	ori.w #25940,26(%a0)
	ori.w #69,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,12(%a0)
	ori.w #22117,16(%a0)
	ori.l #1700021504,20(%a0)
	ori.l #4544101,24(%a0)
	ori.w #25940,30(%a0)
	ori.w #69,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,16(%a0)
	ori.w #22117,20(%a0)
	ori.l #1700021504,24(%a0)
	ori.l #4544101,28(%a0)
	ori.w #25940,2(%a1)
	ori.w #69,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,20(%a0)
	ori.w #22117,24(%a0)
	ori.l #1700021504,28(%a0)
	ori.l #4544101,(%a1)
	ori.w #25940,6(%a1)
	ori.w #69,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,24(%a0)
	ori.w #22117,28(%a0)
	ori.l #1700021504,(%a1)
	ori.l #4544101,4(%a1)
	ori.w #25940,10(%a1)
	ori.w #69,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,28(%a0)
	ori.w #22117,(%a1)
	ori.l #1700021504,4(%a1)
	ori.l #4544101,8(%a1)
	ori.w #25940,14(%a1)
	ori.w #69,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17664,(%a0)
	ori.w #22112,4(%a0)
	ori.l #1700085760,8(%a0)
	ori.l #4478208,12(%a0)
	ori.l #353893,16(%a0)
	ori.w #1364,22(%a0)
	ori.w #69,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #17664,4(%a0)
	ori.w #22112,8(%a0)
	ori.l #1700085760,12(%a0)
	ori.l #4478208,16(%a0)
	ori.l #353893,20(%a0)
	ori.w #1364,26(%a0)
	ori.w #69,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,8(%a0)
	ori.w #22112,12(%a0)
	ori.l #1700085760,16(%a0)
	ori.l #4478208,20(%a0)
	ori.l #353893,24(%a0)
	ori.w #1364,30(%a0)
	ori.w #69,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,12(%a0)
	ori.w #22112,16(%a0)
	ori.l #1700085760,20(%a0)
	ori.l #4478208,24(%a0)
	ori.l #353893,28(%a0)
	ori.w #1364,2(%a1)
	ori.w #69,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,16(%a0)
	ori.w #22112,20(%a0)
	ori.l #1700085760,24(%a0)
	ori.l #4478208,28(%a0)
	ori.l #353893,(%a1)
	ori.w #1364,6(%a1)
	ori.w #69,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,20(%a0)
	ori.w #22112,24(%a0)
	ori.l #1700085760,28(%a0)
	ori.l #4478208,(%a1)
	ori.l #353893,4(%a1)
	ori.w #1364,10(%a1)
	ori.w #69,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,24(%a0)
	ori.w #22112,28(%a0)
	ori.l #1700085760,(%a1)
	ori.l #4478208,4(%a1)
	ori.l #353893,8(%a1)
	ori.w #1364,14(%a1)
	ori.w #69,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #17664,28(%a0)
	ori.w #22112,(%a1)
	ori.l #1700085760,4(%a1)
	ori.l #4478208,8(%a1)
	ori.l #353893,12(%a1)
	ori.w #1364,18(%a1)
	ori.w #69,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #16384,(%a0)
	ori.w #21856,4(%a0)
	ori.w #26197,8(%a0)
	ori.l #88358912,12(%a0)
	ori.l #349536,16(%a0)
	ori.w #26197,22(%a0)
	ori.w #1348,26(%a0)
	ori.w #5,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21856,8(%a0)
	ori.w #26197,12(%a0)
	ori.l #88358912,16(%a0)
	ori.l #349536,20(%a0)
	ori.w #26197,26(%a0)
	ori.w #1348,30(%a0)
	ori.w #5,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21856,12(%a0)
	ori.w #26197,16(%a0)
	ori.l #88358912,20(%a0)
	ori.l #349536,24(%a0)
	ori.w #26197,30(%a0)
	ori.w #1348,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21856,16(%a0)
	ori.w #26197,20(%a0)
	ori.l #88358912,24(%a0)
	ori.l #349536,28(%a0)
	ori.w #26197,2(%a1)
	ori.w #1348,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21856,20(%a0)
	ori.w #26197,24(%a0)
	ori.l #88358912,28(%a0)
	ori.l #349536,(%a1)
	ori.w #26197,6(%a1)
	ori.w #1348,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21856,24(%a0)
	ori.w #26197,28(%a0)
	ori.l #88358912,(%a1)
	ori.l #349536,4(%a1)
	ori.w #26197,10(%a1)
	ori.w #1348,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21856,28(%a0)
	ori.w #26197,(%a1)
	ori.l #88358912,4(%a1)
	ori.l #349536,8(%a1)
	ori.w #26197,14(%a1)
	ori.w #1348,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21856,(%a1)
	ori.w #26197,4(%a1)
	ori.l #88358912,8(%a1)
	ori.l #349536,12(%a1)
	ori.w #26197,18(%a1)
	ori.w #1348,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,(%a0)
	ori.w #21760,4(%a0)
	ori.w #26208,8(%a0)
	ori.l #89473024,12(%a0)
	ori.l #4478208,16(%a0)
	ori.l #353888,20(%a0)
	ori.w #1365,26(%a0)
	ori.w #68,30(%a0)
	ori.w #5,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21760,8(%a0)
	ori.w #26208,12(%a0)
	ori.l #89473024,16(%a0)
	ori.l #4478208,20(%a0)
	ori.l #353888,24(%a0)
	ori.w #1365,30(%a0)
	ori.w #68,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21760,12(%a0)
	ori.w #26208,16(%a0)
	ori.l #89473024,20(%a0)
	ori.l #4478208,24(%a0)
	ori.l #353888,28(%a0)
	ori.w #1365,2(%a1)
	ori.w #68,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21760,16(%a0)
	ori.w #26208,20(%a0)
	ori.l #89473024,24(%a0)
	ori.l #4478208,28(%a0)
	ori.l #353888,(%a1)
	ori.w #1365,6(%a1)
	ori.w #68,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21760,20(%a0)
	ori.w #26208,24(%a0)
	ori.l #89473024,28(%a0)
	ori.l #4478208,(%a1)
	ori.l #353888,4(%a1)
	ori.w #1365,10(%a1)
	ori.w #68,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21760,24(%a0)
	ori.w #26208,28(%a0)
	ori.l #89473024,(%a1)
	ori.l #4478208,4(%a1)
	ori.l #353888,8(%a1)
	ori.w #1365,14(%a1)
	ori.w #68,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #26208,(%a1)
	ori.l #89473024,4(%a1)
	ori.l #4478208,8(%a1)
	ori.l #353888,12(%a1)
	ori.w #1365,18(%a1)
	ori.w #68,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21760,(%a1)
	ori.w #26208,4(%a1)
	ori.l #89473024,8(%a1)
	ori.l #4478208,12(%a1)
	ori.l #353888,16(%a1)
	ori.w #1365,22(%a1)
	ori.w #68,26(%a1)
	ori.w #5,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,(%a0)
	ori.w #21760,4(%a0)
	ori.w #26208,8(%a0)
	ori.w #1365,12(%a0)
	ori.l #4472832,16(%a0)
	ori.l #349440,20(%a0)
	ori.w #26208,26(%a0)
	ori.w #1365,30(%a0)
	ori.w #68,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21760,8(%a0)
	ori.w #26208,12(%a0)
	ori.w #1365,16(%a0)
	ori.l #4472832,20(%a0)
	ori.l #349440,24(%a0)
	ori.w #26208,30(%a0)
	ori.w #1365,2(%a1)
	ori.w #68,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21760,12(%a0)
	ori.w #26208,16(%a0)
	ori.w #1365,20(%a0)
	ori.l #4472832,24(%a0)
	ori.l #349440,28(%a0)
	ori.w #26208,2(%a1)
	ori.w #1365,6(%a1)
	ori.w #68,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21760,16(%a0)
	ori.w #26208,20(%a0)
	ori.w #1365,24(%a0)
	ori.l #4472832,28(%a0)
	ori.l #349440,(%a1)
	ori.w #26208,6(%a1)
	ori.w #1365,10(%a1)
	ori.w #68,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21760,20(%a0)
	ori.w #26208,24(%a0)
	ori.w #1365,28(%a0)
	ori.l #4472832,(%a1)
	ori.l #349440,4(%a1)
	ori.w #26208,10(%a1)
	ori.w #1365,14(%a1)
	ori.w #68,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21760,24(%a0)
	ori.w #26208,28(%a0)
	ori.w #1365,(%a1)
	ori.l #4472832,4(%a1)
	ori.l #349440,8(%a1)
	ori.w #26208,14(%a1)
	ori.w #1365,18(%a1)
	ori.w #68,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #26208,(%a1)
	ori.w #1365,4(%a1)
	ori.l #4472832,8(%a1)
	ori.l #349440,12(%a1)
	ori.w #26208,18(%a1)
	ori.w #1365,22(%a1)
	ori.w #68,26(%a1)
	ori.w #5,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldst1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21760,(%a1)
	ori.w #26208,4(%a1)
	ori.w #1365,8(%a1)
	ori.l #4472832,12(%a1)
	ori.l #349440,16(%a1)
	ori.w #26208,22(%a1)
	ori.w #1365,26(%a1)
	ori.w #68,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #51,2(%a1)
	ori.w #800,6(%a1)
	ori.w #8960,10(%a1)
	ori.l #208896,12(%a1)
	ori.w #51,16(%a1)
	ori.w #800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #51,16(%a1)
	ori.w #800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.l #143360,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #51,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #208896,(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #51,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #51,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.w #8960,26(%a1)
	ori.w #816,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.w #8960,26(%a1)
	ori.w #816,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #51,12(%a1)
	ori.l #208896,16(%a1)
	ori.w #12800,22(%a1)
	ori.w #560,26(%a1)
	ori.w #51,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablest1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #35,6(%a0)
	ori.w #816,10(%a0)
	ori.w #12800,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #35,20(%a0)
	ori.w #816,24(%a0)
	ori.w #12800,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #12800,18(%a0)
	ori.l #208896,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12800,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #35,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #208896,24(%a0)
	ori.w #35,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #35,18(%a0)
	ori.w #816,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #35,(%a1)
	ori.w #816,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #35,22(%a0)
	ori.w #816,26(%a0)
	ori.w #12800,30(%a0)
	ori.l #208896,(%a1)
	ori.w #35,4(%a1)
	ori.w #816,8(%a1)
	ori.w #12800,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #12800,2(%a1)
	ori.l #208896,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #12800,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #35,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #208896,8(%a1)
	ori.w #35,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #35,2(%a1)
	ori.w #816,6(%a1)
	ori.w #12800,10(%a1)
	ori.l #208896,12(%a1)
	ori.w #35,16(%a1)
	ori.w #816,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #12288,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #35,6(%a0)
	ori.w #816,10(%a0)
	ori.l #209408,12(%a0)
	ori.l #2306048,16(%a0)
	ori.w #816,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #12288,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.l #209408,16(%a0)
	ori.l #2306048,20(%a0)
	ori.w #816,24(%a0)
	ori.w #12800,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #35,14(%a0)
	ori.w #816,18(%a0)
	ori.l #209408,20(%a0)
	ori.l #2306048,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12800,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #35,18(%a0)
	ori.w #816,22(%a0)
	ori.l #209408,24(%a0)
	ori.l #2306048,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #35,22(%a0)
	ori.w #816,26(%a0)
	ori.l #209408,28(%a0)
	ori.l #2306048,(%a1)
	ori.w #816,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.l #209408,(%a1)
	ori.l #2306048,4(%a1)
	ori.w #816,8(%a1)
	ori.w #12800,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #35,30(%a0)
	ori.w #816,2(%a1)
	ori.l #209408,4(%a1)
	ori.l #2306048,8(%a1)
	ori.w #816,12(%a1)
	ori.w #12800,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #35,2(%a1)
	ori.w #816,6(%a1)
	ori.l #209408,8(%a1)
	ori.l #2306048,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #803,6(%a0)
	ori.w #12848,10(%a0)
	ori.l #208896,12(%a0)
	ori.w #803,16(%a0)
	ori.w #12848,20(%a0)
	ori.w #12288,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #3,6(%a0)
	ori.w #803,10(%a0)
	ori.w #12848,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #803,20(%a0)
	ori.w #12848,24(%a0)
	ori.w #12288,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #803,14(%a0)
	ori.w #12848,18(%a0)
	ori.l #208896,20(%a0)
	ori.w #803,24(%a0)
	ori.w #12848,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #803,18(%a0)
	ori.w #12848,22(%a0)
	ori.l #208896,24(%a0)
	ori.w #803,28(%a0)
	ori.w #12848,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #803,22(%a0)
	ori.w #12848,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #803,(%a1)
	ori.w #12848,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #803,26(%a0)
	ori.w #12848,30(%a0)
	ori.l #208896,(%a1)
	ori.w #803,4(%a1)
	ori.w #12848,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #803,30(%a0)
	ori.w #12848,2(%a1)
	ori.l #208896,4(%a1)
	ori.w #803,8(%a1)
	ori.w #12848,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #803,2(%a1)
	ori.w #12848,6(%a1)
	ori.l #208896,8(%a1)
	ori.w #803,12(%a1)
	ori.w #12848,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #819,6(%a0)
	ori.l #209408,8(%a0)
	ori.l #2306048,12(%a0)
	ori.w #13104,16(%a0)
	ori.w #12800,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #819,10(%a0)
	ori.l #209408,12(%a0)
	ori.l #2306048,16(%a0)
	ori.w #13104,20(%a0)
	ori.w #12800,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #819,14(%a0)
	ori.l #209408,16(%a0)
	ori.l #2306048,20(%a0)
	ori.w #13104,24(%a0)
	ori.w #12800,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #819,18(%a0)
	ori.l #209408,20(%a0)
	ori.l #2306048,24(%a0)
	ori.w #13104,28(%a0)
	ori.w #12800,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #819,22(%a0)
	ori.l #209408,24(%a0)
	ori.l #2306048,28(%a0)
	ori.w #13104,(%a1)
	ori.w #12800,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #819,26(%a0)
	ori.l #209408,28(%a0)
	ori.l #2306048,(%a1)
	ori.w #13104,4(%a1)
	ori.w #12800,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #819,30(%a0)
	ori.l #209408,(%a1)
	ori.l #2306048,4(%a1)
	ori.w #13104,8(%a1)
	ori.w #12800,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #819,2(%a1)
	ori.l #209408,4(%a1)
	ori.l #2306048,8(%a1)
	ori.w #13104,12(%a1)
	ori.w #12800,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #13107,6(%a0)
	ori.l #2306560,8(%a0)
	ori.w #13107,12(%a0)
	ori.w #12800,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #13107,10(%a0)
	ori.l #2306560,12(%a0)
	ori.w #13107,16(%a0)
	ori.w #12800,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #13107,14(%a0)
	ori.l #2306560,16(%a0)
	ori.w #13107,20(%a0)
	ori.w #12800,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #35,14(%a0)
	ori.w #13107,18(%a0)
	ori.l #2306560,20(%a0)
	ori.w #13107,24(%a0)
	ori.w #12800,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #13107,22(%a0)
	ori.l #2306560,24(%a0)
	ori.w #13107,28(%a0)
	ori.w #12800,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #13107,26(%a0)
	ori.l #2306560,28(%a0)
	ori.w #13107,(%a1)
	ori.w #12800,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #13107,30(%a0)
	ori.l #2306560,(%a1)
	ori.w #13107,4(%a1)
	ori.w #12800,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #13107,2(%a1)
	ori.l #2306560,4(%a1)
	ori.w #13107,8(%a1)
	ori.w #12800,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #803,2(%a0)
	ori.l #209459,4(%a0)
	ori.l #857944064,8(%a0)
	ori.w #12848,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #803,6(%a0)
	ori.l #209459,8(%a0)
	ori.l #857944064,12(%a0)
	ori.w #12848,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #803,10(%a0)
	ori.l #209459,12(%a0)
	ori.l #857944064,16(%a0)
	ori.w #12848,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #803,14(%a0)
	ori.l #209459,16(%a0)
	ori.l #857944064,20(%a0)
	ori.w #12848,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #803,18(%a0)
	ori.l #209459,20(%a0)
	ori.l #857944064,24(%a0)
	ori.w #12848,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #803,22(%a0)
	ori.l #209459,24(%a0)
	ori.l #857944064,28(%a0)
	ori.w #12848,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #803,26(%a0)
	ori.l #209459,28(%a0)
	ori.l #857944064,(%a1)
	ori.w #12848,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #803,30(%a0)
	ori.l #209459,(%a1)
	ori.l #857944064,4(%a1)
	ori.w #12848,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,2(%a0)
	ori.l #857944627,4(%a0)
	ori.w #12851,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,6(%a0)
	ori.l #857944627,8(%a0)
	ori.w #12851,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,10(%a0)
	ori.l #857944627,12(%a0)
	ori.w #12851,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,14(%a0)
	ori.l #857944627,16(%a0)
	ori.w #12851,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,18(%a0)
	ori.l #857944627,20(%a0)
	ori.w #12851,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,22(%a0)
	ori.l #857944627,24(%a0)
	ori.w #12851,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13091,26(%a0)
	ori.l #857944627,28(%a0)
	ori.w #12851,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13091,30(%a0)
	ori.l #857944627,(%a1)
	ori.w #12851,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,(%a0)
	ori.l #842216227,4(%a0)
	ori.w #12851,10(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,4(%a0)
	ori.l #842216227,8(%a0)
	ori.w #12851,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,8(%a0)
	ori.l #842216227,12(%a0)
	ori.w #12851,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,12(%a0)
	ori.l #842216227,16(%a0)
	ori.w #12851,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,16(%a0)
	ori.l #842216227,20(%a0)
	ori.w #12851,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13091,20(%a0)
	ori.l #842216227,24(%a0)
	ori.w #12851,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13091,24(%a0)
	ori.l #842216227,28(%a0)
	ori.w #12851,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13091,28(%a0)
	ori.l #842216227,(%a1)
	ori.w #12851,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13088,(%a0)
	ori.l #842215424,4(%a0)
	ori.l #209699,8(%a0)
	ori.w #563,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13088,4(%a0)
	ori.l #842215424,8(%a0)
	ori.l #209699,12(%a0)
	ori.w #563,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13088,8(%a0)
	ori.l #842215424,12(%a0)
	ori.l #209699,16(%a0)
	ori.w #563,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13088,12(%a0)
	ori.l #842215424,16(%a0)
	ori.l #209699,20(%a0)
	ori.w #563,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13088,16(%a0)
	ori.l #842215424,20(%a0)
	ori.l #209699,24(%a0)
	ori.w #563,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13088,20(%a0)
	ori.l #842215424,24(%a0)
	ori.l #209699,28(%a0)
	ori.w #563,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13088,24(%a0)
	ori.l #842215424,28(%a0)
	ori.l #209699,(%a1)
	ori.w #563,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13088,28(%a0)
	ori.l #842215424,(%a1)
	ori.l #209699,4(%a1)
	ori.w #563,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12835,4(%a0)
	ori.l #3355392,8(%a0)
	ori.w #12835,14(%a0)
	ori.w #51,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,4(%a0)
	ori.w #12835,8(%a0)
	ori.l #3355392,12(%a0)
	ori.w #12835,18(%a0)
	ori.w #51,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,8(%a0)
	ori.w #12835,12(%a0)
	ori.l #3355392,16(%a0)
	ori.w #12835,22(%a0)
	ori.w #51,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,12(%a0)
	ori.w #12835,16(%a0)
	ori.l #3355392,20(%a0)
	ori.w #12835,26(%a0)
	ori.w #51,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,16(%a0)
	ori.w #12835,20(%a0)
	ori.l #3355392,24(%a0)
	ori.w #12835,30(%a0)
	ori.w #51,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,20(%a0)
	ori.w #12835,24(%a0)
	ori.l #3355392,28(%a0)
	ori.w #12835,2(%a1)
	ori.w #51,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,24(%a0)
	ori.w #12835,28(%a0)
	ori.l #3355392,(%a1)
	ori.w #12835,6(%a1)
	ori.w #51,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,28(%a0)
	ori.w #12835,(%a1)
	ori.l #3355392,4(%a1)
	ori.w #12835,10(%a1)
	ori.w #51,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12832,4(%a0)
	ori.l #3354624,8(%a0)
	ori.l #209664,12(%a0)
	ori.w #547,18(%a0)
	ori.w #51,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,4(%a0)
	ori.w #12832,8(%a0)
	ori.l #3354624,12(%a0)
	ori.l #209664,16(%a0)
	ori.w #547,22(%a0)
	ori.w #51,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #13056,8(%a0)
	ori.w #12832,12(%a0)
	ori.l #3354624,16(%a0)
	ori.l #209664,20(%a0)
	ori.w #547,26(%a0)
	ori.w #51,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,12(%a0)
	ori.w #12832,16(%a0)
	ori.l #3354624,20(%a0)
	ori.l #209664,24(%a0)
	ori.w #547,30(%a0)
	ori.w #51,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,16(%a0)
	ori.w #12832,20(%a0)
	ori.l #3354624,24(%a0)
	ori.l #209664,28(%a0)
	ori.w #547,2(%a1)
	ori.w #51,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,20(%a0)
	ori.w #12832,24(%a0)
	ori.l #3354624,28(%a0)
	ori.l #209664,(%a1)
	ori.w #547,6(%a1)
	ori.w #51,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,24(%a0)
	ori.w #12832,28(%a0)
	ori.l #3354624,(%a1)
	ori.l #209664,4(%a1)
	ori.w #547,10(%a1)
	ori.w #51,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #13056,28(%a0)
	ori.w #12832,(%a1)
	ori.l #3354624,4(%a1)
	ori.l #209664,8(%a1)
	ori.w #547,14(%a1)
	ori.w #51,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #12288,(%a0)
	ori.w #13088,4(%a0)
	ori.w #563,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13088,18(%a0)
	ori.w #563,22(%a0)
	ori.w #3,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #12288,4(%a0)
	ori.w #13088,8(%a0)
	ori.w #563,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #13088,22(%a0)
	ori.w #563,26(%a0)
	ori.w #3,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13088,12(%a0)
	ori.w #563,16(%a0)
	ori.l #208896,20(%a0)
	ori.w #13088,26(%a0)
	ori.w #563,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13088,16(%a0)
	ori.w #563,20(%a0)
	ori.l #208896,24(%a0)
	ori.w #13088,30(%a0)
	ori.w #563,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13088,20(%a0)
	ori.w #563,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #13088,2(%a1)
	ori.w #563,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13088,24(%a0)
	ori.w #563,28(%a0)
	ori.l #208896,(%a1)
	ori.w #13088,6(%a1)
	ori.w #563,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13088,28(%a0)
	ori.w #563,(%a1)
	ori.l #208896,4(%a1)
	ori.w #13088,10(%a1)
	ori.w #563,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13088,(%a1)
	ori.w #563,4(%a1)
	ori.l #208896,8(%a1)
	ori.w #13088,14(%a1)
	ori.w #563,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	ori.w #12288,(%a0)
	ori.w #13056,4(%a0)
	ori.w #544,8(%a0)
	ori.l #3354624,12(%a0)
	ori.l #209664,16(%a0)
	ori.w #544,22(%a0)
	ori.w #51,26(%a0)
	ori.w #3,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,4(%a0)
	ori.w #13056,8(%a0)
	ori.w #544,12(%a0)
	ori.l #3354624,16(%a0)
	ori.l #209664,20(%a0)
	ori.w #544,26(%a0)
	ori.w #51,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #544,16(%a0)
	ori.l #3354624,20(%a0)
	ori.l #209664,24(%a0)
	ori.w #544,30(%a0)
	ori.w #51,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #544,20(%a0)
	ori.l #3354624,24(%a0)
	ori.l #209664,28(%a0)
	ori.w #544,2(%a1)
	ori.w #51,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13056,20(%a0)
	ori.w #544,24(%a0)
	ori.l #3354624,28(%a0)
	ori.l #209664,(%a1)
	ori.w #544,6(%a1)
	ori.w #51,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13056,24(%a0)
	ori.w #544,28(%a0)
	ori.l #3354624,(%a1)
	ori.l #209664,4(%a1)
	ori.w #544,10(%a1)
	ori.w #51,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #544,(%a1)
	ori.l #3354624,4(%a1)
	ori.l #209664,8(%a1)
	ori.w #544,14(%a1)
	ori.w #51,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13056,(%a1)
	ori.w #544,4(%a1)
	ori.l #3354624,8(%a1)
	ori.l #209664,12(%a1)
	ori.w #544,18(%a1)
	ori.w #51,22(%a1)
	ori.w #3,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,(%a0)
	ori.w #13056,4(%a0)
	ori.w #544,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #13056,22(%a0)
	ori.w #544,26(%a0)
	ori.w #51,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,4(%a0)
	ori.w #13056,8(%a0)
	ori.w #544,12(%a0)
	ori.w #51,16(%a0)
	ori.l #208896,20(%a0)
	ori.w #13056,26(%a0)
	ori.w #544,30(%a0)
	ori.w #51,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #544,16(%a0)
	ori.w #51,20(%a0)
	ori.l #208896,24(%a0)
	ori.w #13056,30(%a0)
	ori.w #544,2(%a1)
	ori.w #51,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #544,20(%a0)
	ori.w #51,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #13056,2(%a1)
	ori.w #544,6(%a1)
	ori.w #51,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13056,20(%a0)
	ori.w #544,24(%a0)
	ori.w #51,28(%a0)
	ori.l #208896,(%a1)
	ori.w #13056,6(%a1)
	ori.w #544,10(%a1)
	ori.w #51,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13056,24(%a0)
	ori.w #544,28(%a0)
	ori.w #51,(%a1)
	ori.l #208896,4(%a1)
	ori.w #13056,10(%a1)
	ori.w #544,14(%a1)
	ori.w #51,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #544,(%a1)
	ori.w #51,4(%a1)
	ori.l #208896,8(%a1)
	ori.w #13056,14(%a1)
	ori.w #544,18(%a1)
	ori.w #51,22(%a1)
	ori.w #3,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablest1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	st 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	st 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13056,(%a1)
	ori.w #544,4(%a1)
	ori.w #51,8(%a1)
	ori.l #208896,12(%a1)
	ori.w #13056,18(%a1)
	ori.w #544,22(%a1)
	ori.w #51,26(%a1)
	ori.w #3,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #288,2(%a1)
	ori.w #8960,6(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #18,2(%a1)
	ori.w #560,6(%a1)
	ori.w #12800,10(%a1)
	ori.l #135168,12(%a1)
	ori.w #18,16(%a1)
	ori.w #560,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #288,2(%a1)
	ori.w #8960,6(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #18,16(%a1)
	ori.w #560,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.w #33,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #135168,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #288,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #528,30(%a0)
	ori.w #18,(%a1)
	ori.w #560,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.l #73728,(%a1)
	ori.w #35,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #4608,2(%a1)
	ori.l #143360,4(%a1)
	ori.l #204800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.l #204800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #18,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.l #73728,(%a1)
	ori.l #143360,4(%a1)
	ori.w #50,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #18,(%a1)
	ori.w #35,4(%a1)
	ori.w #800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #288,(%a1)
	ori.w #560,4(%a1)
	ori.w #800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #4608,16(%a0)
	ori.w #8960,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #8448,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #8448,12(%a0)
	ori.w #288,16(%a0)
	ori.w #560,20(%a0)
	ori.w #800,24(%a0)
	ori.w #528,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #12800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #288,16(%a0)
	ori.w #35,20(%a0)
	ori.w #50,24(%a0)
	ori.w #33,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.l #143360,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #800,8(%a0)
	ori.w #528,12(%a0)
	ori.w #18,16(%a0)
	ori.w #35,20(%a0)
	ori.l #204800,24(%a0)
	ori.l #135168,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #2,22(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #2,14(%a0)
	ori.w #8192,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #8960,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.w #18,16(%a0)
	ori.l #143360,20(%a0)
	ori.w #12800,26(%a0)
	ori.w #8448,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #18,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #73728,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #2,30(%a0)
	ori.w #8192,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #2,6(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #800,8(%a0)
	ori.w #33,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #12800,26(%a0)
	ori.w #528,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #800,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #3,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #3,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.l #73728,16(%a0)
	ori.w #8960,22(%a0)
	ori.w #800,26(%a0)
	ori.w #33,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #800,8(%a1)
	ori.w #33,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.w #12800,26(%a1)
	ori.w #528,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,(%a0)
	ori.w #560,4(%a0)
	ori.w #50,8(%a0)
	ori.l #135168,12(%a0)
	ori.w #4608,18(%a0)
	ori.w #560,22(%a0)
	ori.w #50,26(%a0)
	ori.w #2,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,(%a0)
	ori.w #35,4(%a0)
	ori.l #204800,8(%a0)
	ori.w #8448,14(%a0)
	ori.w #288,18(%a0)
	ori.w #35,22(%a0)
	ori.w #3,26(%a0)
	ori.w #8192,24(%a1)
	ori.w #8448,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,(%a0)
	ori.l #143360,4(%a0)
	ori.w #12800,10(%a0)
	ori.w #528,14(%a0)
	ori.w #18,18(%a0)
	ori.w #2,22(%a0)
	ori.w #12288,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #528,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #73728,(%a0)
	ori.w #8960,6(%a0)
	ori.w #800,10(%a0)
	ori.w #33,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #800,24(%a1)
	ori.w #33,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,2(%a0)
	ori.w #560,6(%a0)
	ori.w #50,10(%a0)
	ori.w #2,14(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #560,20(%a1)
	ori.w #50,24(%a1)
	ori.l #135168,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #288,2(%a0)
	ori.w #35,6(%a0)
	ori.w #3,10(%a0)
	ori.w #8192,8(%a1)
	ori.w #8448,12(%a1)
	ori.w #288,16(%a1)
	ori.w #35,20(%a1)
	ori.l #204800,24(%a1)
	ori.w #8448,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #18,2(%a0)
	ori.w #2,6(%a0)
	ori.w #12288,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #528,12(%a1)
	ori.w #18,16(%a1)
	ori.l #143360,20(%a1)
	ori.w #12800,26(%a1)
	ori.w #528,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #800,8(%a1)
	ori.w #33,12(%a1)
	ori.l #73728,16(%a1)
	ori.w #8960,22(%a1)
	ori.w #800,26(%a1)
	ori.w #33,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
steelsf1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,2(%a0)
	ori.w #49,6(%a0)
	ori.w #544,10(%a0)
	ori.w #4864,14(%a0)
	ori.l #139264,16(%a0)
	ori.w #49,20(%a0)
	ori.w #544,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #49,10(%a0)
	ori.w #544,14(%a0)
	ori.w #4864,18(%a0)
	ori.l #139264,20(%a0)
	ori.w #49,24(%a0)
	ori.w #544,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #544,18(%a0)
	ori.w #4864,22(%a0)
	ori.l #139264,24(%a0)
	ori.w #49,28(%a0)
	ori.w #544,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #49,18(%a0)
	ori.w #544,22(%a0)
	ori.w #4864,26(%a0)
	ori.l #139264,28(%a0)
	ori.w #49,(%a1)
	ori.w #544,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #49,22(%a0)
	ori.w #544,26(%a0)
	ori.w #4864,30(%a0)
	ori.l #139264,(%a1)
	ori.w #49,4(%a1)
	ori.w #544,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #49,26(%a0)
	ori.w #544,30(%a0)
	ori.w #4864,2(%a1)
	ori.l #139264,4(%a1)
	ori.w #49,8(%a1)
	ori.w #544,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #544,2(%a1)
	ori.w #4864,6(%a1)
	ori.l #139264,8(%a1)
	ori.w #49,12(%a1)
	ori.w #544,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #49,2(%a1)
	ori.w #544,6(%a1)
	ori.w #4864,10(%a1)
	ori.l #139264,12(%a1)
	ori.w #49,16(%a1)
	ori.w #544,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #2,2(%a0)
	ori.w #49,6(%a0)
	ori.w #544,10(%a0)
	ori.l #135936,12(%a0)
	ori.l #3219456,16(%a0)
	ori.w #544,20(%a0)
	ori.w #4864,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,6(%a0)
	ori.w #49,10(%a0)
	ori.w #544,14(%a0)
	ori.l #135936,16(%a0)
	ori.l #3219456,20(%a0)
	ori.w #544,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #544,18(%a0)
	ori.l #135936,20(%a0)
	ori.l #3219456,24(%a0)
	ori.w #544,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #49,18(%a0)
	ori.w #544,22(%a0)
	ori.l #135936,24(%a0)
	ori.l #3219456,28(%a0)
	ori.w #544,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #49,22(%a0)
	ori.w #544,26(%a0)
	ori.l #135936,28(%a0)
	ori.l #3219456,(%a1)
	ori.w #544,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #49,26(%a0)
	ori.w #544,30(%a0)
	ori.l #135936,(%a1)
	ori.l #3219456,4(%a1)
	ori.w #544,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #544,2(%a1)
	ori.l #135936,4(%a1)
	ori.l #3219456,8(%a1)
	ori.w #544,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #49,2(%a1)
	ori.w #544,6(%a1)
	ori.l #135936,8(%a1)
	ori.l #3219456,12(%a1)
	ori.w #544,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #2,2(%a0)
	ori.w #561,6(%a0)
	ori.w #4896,10(%a0)
	ori.l #139264,12(%a0)
	ori.w #561,16(%a0)
	ori.w #4896,20(%a0)
	ori.w #8192,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #2,6(%a0)
	ori.w #561,10(%a0)
	ori.w #4896,14(%a0)
	ori.l #139264,16(%a0)
	ori.w #561,20(%a0)
	ori.w #4896,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #561,14(%a0)
	ori.w #4896,18(%a0)
	ori.l #139264,20(%a0)
	ori.w #561,24(%a0)
	ori.w #4896,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,14(%a0)
	ori.w #561,18(%a0)
	ori.w #4896,22(%a0)
	ori.l #139264,24(%a0)
	ori.w #561,28(%a0)
	ori.w #4896,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,18(%a0)
	ori.w #561,22(%a0)
	ori.w #4896,26(%a0)
	ori.l #139264,28(%a0)
	ori.w #561,(%a1)
	ori.w #4896,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,22(%a0)
	ori.w #561,26(%a0)
	ori.w #4896,30(%a0)
	ori.l #139264,(%a1)
	ori.w #561,4(%a1)
	ori.w #4896,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #561,30(%a0)
	ori.w #4896,2(%a1)
	ori.l #139264,4(%a1)
	ori.w #561,8(%a1)
	ori.w #4896,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,30(%a0)
	ori.w #561,2(%a1)
	ori.w #4896,6(%a1)
	ori.l #139264,8(%a1)
	ori.w #561,12(%a1)
	ori.w #4896,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,2(%a0)
	ori.w #545,6(%a0)
	ori.l #135936,8(%a0)
	ori.l #3219456,12(%a0)
	ori.w #4640,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,6(%a0)
	ori.w #545,10(%a0)
	ori.l #135936,12(%a0)
	ori.l #3219456,16(%a0)
	ori.w #4640,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,10(%a0)
	ori.w #545,14(%a0)
	ori.l #135936,16(%a0)
	ori.l #3219456,20(%a0)
	ori.w #4640,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,14(%a0)
	ori.w #545,18(%a0)
	ori.l #135936,20(%a0)
	ori.l #3219456,24(%a0)
	ori.w #4640,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,18(%a0)
	ori.w #545,22(%a0)
	ori.l #135936,24(%a0)
	ori.l #3219456,28(%a0)
	ori.w #4640,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,22(%a0)
	ori.w #545,26(%a0)
	ori.l #135936,28(%a0)
	ori.l #3219456,(%a1)
	ori.w #4640,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,26(%a0)
	ori.w #545,30(%a0)
	ori.l #135936,(%a1)
	ori.l #3219456,4(%a1)
	ori.w #4640,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,30(%a0)
	ori.w #545,2(%a1)
	ori.l #135936,4(%a1)
	ori.l #3219456,8(%a1)
	ori.w #4640,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,2(%a0)
	ori.w #4641,6(%a0)
	ori.l #3285760,8(%a0)
	ori.w #4641,12(%a0)
	ori.w #8960,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,6(%a0)
	ori.w #4641,10(%a0)
	ori.l #3285760,12(%a0)
	ori.w #4641,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,10(%a0)
	ori.w #4641,14(%a0)
	ori.l #3285760,16(%a0)
	ori.w #4641,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #50,14(%a0)
	ori.w #4641,18(%a0)
	ori.l #3285760,20(%a0)
	ori.w #4641,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,18(%a0)
	ori.w #4641,22(%a0)
	ori.l #3285760,24(%a0)
	ori.w #4641,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,22(%a0)
	ori.w #4641,26(%a0)
	ori.l #3285760,28(%a0)
	ori.w #4641,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,26(%a0)
	ori.w #4641,30(%a0)
	ori.l #3285760,(%a1)
	ori.w #4641,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #50,30(%a0)
	ori.w #4641,2(%a1)
	ori.l #3285760,4(%a1)
	ori.w #4641,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #562,2(%a0)
	ori.l #135969,4(%a0)
	ori.l #305209344,8(%a0)
	ori.w #8992,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #562,6(%a0)
	ori.l #135969,8(%a0)
	ori.l #305209344,12(%a0)
	ori.w #8992,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #562,10(%a0)
	ori.l #135969,12(%a0)
	ori.l #305209344,16(%a0)
	ori.w #8992,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #562,14(%a0)
	ori.l #135969,16(%a0)
	ori.l #305209344,20(%a0)
	ori.w #8992,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #562,18(%a0)
	ori.l #135969,20(%a0)
	ori.l #305209344,24(%a0)
	ori.w #8992,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #562,22(%a0)
	ori.l #135969,24(%a0)
	ori.l #305209344,28(%a0)
	ori.w #8992,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #562,26(%a0)
	ori.l #135969,28(%a0)
	ori.l #305209344,(%a1)
	ori.w #8992,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #562,30(%a0)
	ori.l #135969,(%a1)
	ori.l #305209344,4(%a1)
	ori.w #8992,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,2(%a0)
	ori.l #305275681,4(%a0)
	ori.w #8993,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,6(%a0)
	ori.l #305275681,8(%a0)
	ori.w #8993,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,10(%a0)
	ori.l #305275681,12(%a0)
	ori.w #8993,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,14(%a0)
	ori.l #305275681,16(%a0)
	ori.w #8993,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,18(%a0)
	ori.l #305275681,20(%a0)
	ori.w #8993,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,22(%a0)
	ori.l #305275681,24(%a0)
	ori.w #8993,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4658,26(%a0)
	ori.l #305275681,28(%a0)
	ori.w #8993,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4658,30(%a0)
	ori.l #305275681,(%a1)
	ori.w #8993,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,(%a0)
	ori.l #589374241,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,4(%a0)
	ori.l #589374241,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,8(%a0)
	ori.l #589374241,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,12(%a0)
	ori.l #589374241,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,16(%a0)
	ori.l #589374241,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,20(%a0)
	ori.l #589374241,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #305271346,24(%a0)
	ori.l #589374241,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #305271346,28(%a0)
	ori.l #589374241,(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,(%a0)
	ori.l #589369906,4(%a0)
	ori.w #8993,10(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,4(%a0)
	ori.l #589369906,8(%a0)
	ori.w #8993,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,8(%a0)
	ori.l #589369906,12(%a0)
	ori.w #8993,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,12(%a0)
	ori.l #589369906,16(%a0)
	ori.w #8993,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,16(%a0)
	ori.l #589369906,20(%a0)
	ori.w #8993,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4658,20(%a0)
	ori.l #589369906,24(%a0)
	ori.w #8993,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4658,24(%a0)
	ori.l #589369906,28(%a0)
	ori.w #8993,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4658,28(%a0)
	ori.l #589369906,(%a1)
	ori.w #8993,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4656,(%a0)
	ori.l #589434880,4(%a0)
	ori.l #74290,8(%a0)
	ori.w #801,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4656,4(%a0)
	ori.l #589434880,8(%a0)
	ori.l #74290,12(%a0)
	ori.w #801,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4656,8(%a0)
	ori.l #589434880,12(%a0)
	ori.l #74290,16(%a0)
	ori.w #801,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4656,12(%a0)
	ori.l #589434880,16(%a0)
	ori.l #74290,20(%a0)
	ori.w #801,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4656,16(%a0)
	ori.l #589434880,20(%a0)
	ori.l #74290,24(%a0)
	ori.w #801,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4656,20(%a0)
	ori.l #589434880,24(%a0)
	ori.l #74290,28(%a0)
	ori.w #801,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4656,24(%a0)
	ori.l #589434880,28(%a0)
	ori.l #74290,(%a1)
	ori.w #801,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4656,28(%a0)
	ori.l #589434880,(%a1)
	ori.l #74290,4(%a1)
	ori.w #801,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #9010,4(%a0)
	ori.l #2167296,8(%a0)
	ori.w #9010,14(%a0)
	ori.w #33,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,4(%a0)
	ori.w #9010,8(%a0)
	ori.l #2167296,12(%a0)
	ori.w #9010,18(%a0)
	ori.w #33,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,8(%a0)
	ori.w #9010,12(%a0)
	ori.l #2167296,16(%a0)
	ori.w #9010,22(%a0)
	ori.w #33,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,12(%a0)
	ori.w #9010,16(%a0)
	ori.l #2167296,20(%a0)
	ori.w #9010,26(%a0)
	ori.w #33,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,16(%a0)
	ori.w #9010,20(%a0)
	ori.l #2167296,24(%a0)
	ori.w #9010,30(%a0)
	ori.w #33,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,20(%a0)
	ori.w #9010,24(%a0)
	ori.l #2167296,28(%a0)
	ori.w #9010,2(%a1)
	ori.w #33,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,24(%a0)
	ori.w #9010,28(%a0)
	ori.l #2167296,(%a1)
	ori.w #9010,6(%a1)
	ori.w #33,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,28(%a0)
	ori.w #9010,(%a1)
	ori.l #2167296,4(%a1)
	ori.w #9010,10(%a1)
	ori.w #33,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,(%a0)
	ori.w #9008,4(%a0)
	ori.l #2232320,8(%a0)
	ori.l #74240,12(%a0)
	ori.w #818,18(%a0)
	ori.w #33,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,4(%a0)
	ori.w #9008,8(%a0)
	ori.l #2232320,12(%a0)
	ori.l #74240,16(%a0)
	ori.w #818,22(%a0)
	ori.w #33,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4608,8(%a0)
	ori.w #9008,12(%a0)
	ori.l #2232320,16(%a0)
	ori.l #74240,20(%a0)
	ori.w #818,26(%a0)
	ori.w #33,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,12(%a0)
	ori.w #9008,16(%a0)
	ori.l #2232320,20(%a0)
	ori.l #74240,24(%a0)
	ori.w #818,30(%a0)
	ori.w #33,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,16(%a0)
	ori.w #9008,20(%a0)
	ori.l #2232320,24(%a0)
	ori.l #74240,28(%a0)
	ori.w #818,2(%a1)
	ori.w #33,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,20(%a0)
	ori.w #9008,24(%a0)
	ori.l #2232320,28(%a0)
	ori.l #74240,(%a1)
	ori.w #818,6(%a1)
	ori.w #33,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,24(%a0)
	ori.w #9008,28(%a0)
	ori.l #2232320,(%a1)
	ori.l #74240,4(%a1)
	ori.w #818,10(%a1)
	ori.w #33,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4608,28(%a0)
	ori.w #9008,(%a1)
	ori.l #2232320,4(%a1)
	ori.l #74240,8(%a1)
	ori.w #818,14(%a1)
	ori.w #33,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #8752,4(%a0)
	ori.w #802,8(%a0)
	ori.l #69632,12(%a0)
	ori.w #8752,18(%a0)
	ori.w #802,22(%a0)
	ori.w #1,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4096,4(%a0)
	ori.w #8752,8(%a0)
	ori.w #802,12(%a0)
	ori.l #69632,16(%a0)
	ori.w #8752,22(%a0)
	ori.w #802,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8752,12(%a0)
	ori.w #802,16(%a0)
	ori.l #69632,20(%a0)
	ori.w #8752,26(%a0)
	ori.w #802,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8752,16(%a0)
	ori.w #802,20(%a0)
	ori.l #69632,24(%a0)
	ori.w #8752,30(%a0)
	ori.w #802,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8752,20(%a0)
	ori.w #802,24(%a0)
	ori.l #69632,28(%a0)
	ori.w #8752,2(%a1)
	ori.w #802,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8752,24(%a0)
	ori.w #802,28(%a0)
	ori.l #69632,(%a1)
	ori.w #8752,6(%a1)
	ori.w #802,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8752,28(%a0)
	ori.w #802,(%a1)
	ori.l #69632,4(%a1)
	ori.w #8752,10(%a1)
	ori.w #802,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8752,(%a1)
	ori.w #802,4(%a1)
	ori.l #69632,8(%a1)
	ori.w #8752,14(%a1)
	ori.w #802,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #8704,4(%a0)
	ori.w #816,8(%a0)
	ori.l #2232320,12(%a0)
	ori.l #74240,16(%a0)
	ori.w #816,22(%a0)
	ori.w #34,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #8704,8(%a0)
	ori.w #816,12(%a0)
	ori.l #2232320,16(%a0)
	ori.l #74240,20(%a0)
	ori.w #816,26(%a0)
	ori.w #34,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8704,12(%a0)
	ori.w #816,16(%a0)
	ori.l #2232320,20(%a0)
	ori.l #74240,24(%a0)
	ori.w #816,30(%a0)
	ori.w #34,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8704,16(%a0)
	ori.w #816,20(%a0)
	ori.l #2232320,24(%a0)
	ori.l #74240,28(%a0)
	ori.w #816,2(%a1)
	ori.w #34,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8704,20(%a0)
	ori.w #816,24(%a0)
	ori.l #2232320,28(%a0)
	ori.l #74240,(%a1)
	ori.w #816,6(%a1)
	ori.w #34,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8704,24(%a0)
	ori.w #816,28(%a0)
	ori.l #2232320,(%a1)
	ori.l #74240,4(%a1)
	ori.w #816,10(%a1)
	ori.w #34,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8704,28(%a0)
	ori.w #816,(%a1)
	ori.l #2232320,4(%a1)
	ori.l #74240,8(%a1)
	ori.w #816,14(%a1)
	ori.w #34,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8704,(%a1)
	ori.w #816,4(%a1)
	ori.l #2232320,8(%a1)
	ori.l #74240,12(%a1)
	ori.w #816,18(%a1)
	ori.w #34,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #8704,4(%a0)
	ori.w #816,8(%a0)
	ori.w #34,12(%a0)
	ori.l #69632,16(%a0)
	ori.w #8704,22(%a0)
	ori.w #816,26(%a0)
	ori.w #34,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #8704,8(%a0)
	ori.w #816,12(%a0)
	ori.w #34,16(%a0)
	ori.l #69632,20(%a0)
	ori.w #8704,26(%a0)
	ori.w #816,30(%a0)
	ori.w #34,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #8704,12(%a0)
	ori.w #816,16(%a0)
	ori.w #34,20(%a0)
	ori.l #69632,24(%a0)
	ori.w #8704,30(%a0)
	ori.w #816,2(%a1)
	ori.w #34,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #8704,16(%a0)
	ori.w #816,20(%a0)
	ori.w #34,24(%a0)
	ori.l #69632,28(%a0)
	ori.w #8704,2(%a1)
	ori.w #816,6(%a1)
	ori.w #34,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #8704,20(%a0)
	ori.w #816,24(%a0)
	ori.w #34,28(%a0)
	ori.l #69632,(%a1)
	ori.w #8704,6(%a1)
	ori.w #816,10(%a1)
	ori.w #34,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #8704,24(%a0)
	ori.w #816,28(%a0)
	ori.w #34,(%a1)
	ori.l #69632,4(%a1)
	ori.w #8704,10(%a1)
	ori.w #816,14(%a1)
	ori.w #34,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #8704,28(%a0)
	ori.w #816,(%a1)
	ori.w #34,4(%a1)
	ori.l #69632,8(%a1)
	ori.w #8704,14(%a1)
	ori.w #816,18(%a1)
	ori.w #34,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
steelsf1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #8704,(%a1)
	ori.w #816,4(%a1)
	ori.w #34,8(%a1)
	ori.l #69632,12(%a1)
	ori.w #8704,18(%a1)
	ori.w #816,22(%a1)
	ori.w #34,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #274,2(%a1)
	ori.w #4656,6(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #17,2(%a1)
	ori.w #291,6(%a1)
	ori.w #8976,10(%a1)
	ori.l #200960,12(%a1)
	ori.l #1122304,16(%a1)
	ori.w #291,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #274,2(%a1)
	ori.w #4656,6(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #1122304,16(%a1)
	ori.w #291,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.w #785,28(%a0)
	ori.w #8192,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #4608,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.l #200960,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #274,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #785,30(%a0)
	ori.l #1122304,(%a1)
	ori.w #291,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #49,30(%a0)
	ori.l #70144,(%a1)
	ori.l #1191936,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #4384,2(%a1)
	ori.l #74496,4(%a1)
	ori.l #143616,8(%a1)
	ori.l #3215360,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.l #143616,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.l #1122304,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #70144,(%a1)
	ori.l #74496,4(%a1)
	ori.l #2297856,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #1122304,(%a1)
	ori.l #1191936,4(%a1)
	ori.w #561,8(%a1)
	ori.w #785,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #274,(%a1)
	ori.w #291,4(%a1)
	ori.w #561,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4384,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #4656,20(%a0)
	ori.w #8976,24(%a0)
	ori.w #12560,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #12560,12(%a0)
	ori.w #274,16(%a0)
	ori.w #291,20(%a0)
	ori.w #561,24(%a0)
	ori.w #785,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #8976,8(%a0)
	ori.w #785,12(%a0)
	ori.w #274,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #2297856,24(%a0)
	ori.l #3215360,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #74496,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #561,8(%a0)
	ori.w #785,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #1191936,20(%a0)
	ori.l #143616,24(%a0)
	ori.l #200960,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.l #74496,20(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,16(%a1)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,8(%a1)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #4656,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #1122304,16(%a0)
	ori.l #74496,20(%a0)
	ori.w #8976,26(%a0)
	ori.w #12560,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #274,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #70144,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,(%a1)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #1,6(%a0)
	ori.w #4608,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.w #561,8(%a0)
	ori.l #3215360,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #8976,26(%a0)
	ori.w #785,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #561,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,20(%a1)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #2,26(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,4(%a1)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.l #70144,16(%a0)
	ori.w #4656,22(%a0)
	ori.w #561,26(%a0)
	ori.w #49,30(%a0)
	ori.w #4096,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #4096,12(%a1)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #561,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.w #8976,26(%a1)
	ori.w #785,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,(%a0)
	ori.w #291,4(%a0)
	ori.l #2297856,8(%a0)
	ori.l #200960,12(%a0)
	ori.w #4384,18(%a0)
	ori.w #291,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #4096,24(%a1)
	ori.w #4352,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,(%a0)
	ori.l #1191936,4(%a0)
	ori.l #143616,8(%a0)
	ori.w #12560,14(%a0)
	ori.w #274,18(%a0)
	ori.w #18,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,20(%a1)
	ori.w #12544,24(%a1)
	ori.w #12560,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1122304,(%a0)
	ori.l #74496,4(%a0)
	ori.w #8976,10(%a0)
	ori.w #785,14(%a0)
	ori.w #17,18(%a0)
	ori.w #1,22(%a0)
	ori.w #8192,16(%a1)
	ori.w #8960,20(%a1)
	ori.w #8976,24(%a1)
	ori.w #785,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #70144,(%a0)
	ori.w #4656,6(%a0)
	ori.w #561,10(%a0)
	ori.w #49,14(%a0)
	ori.w #1,18(%a0)
	ori.w #4096,12(%a1)
	ori.w #4608,16(%a1)
	ori.w #4656,20(%a1)
	ori.w #561,24(%a1)
	ori.l #3215360,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,2(%a0)
	ori.w #291,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #4096,8(%a1)
	ori.w #4352,12(%a1)
	ori.w #4384,16(%a1)
	ori.w #291,20(%a1)
	ori.l #2297856,24(%a1)
	ori.l #200960,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #274,2(%a0)
	ori.w #18,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,4(%a1)
	ori.w #12544,8(%a1)
	ori.w #12560,12(%a1)
	ori.w #274,16(%a1)
	ori.l #1191936,20(%a1)
	ori.l #143616,24(%a1)
	ori.w #12560,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17,2(%a0)
	ori.w #1,6(%a0)
	ori.w #8192,(%a1)
	ori.w #8960,4(%a1)
	ori.w #8976,8(%a1)
	ori.w #785,12(%a1)
	ori.l #1122304,16(%a1)
	ori.l #74496,20(%a1)
	ori.w #8976,26(%a1)
	ori.w #785,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1,2(%a0)
	ori.w #4608,(%a1)
	ori.w #4656,4(%a1)
	ori.w #561,8(%a1)
	ori.l #3215360,12(%a1)
	ori.l #70144,16(%a1)
	ori.w #4656,22(%a1)
	ori.w #561,26(%a1)
	ori.w #49,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
thicksf1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #33,6(%a0)
	ori.w #305,10(%a0)
	ori.w #4624,14(%a0)
	ori.l #201472,16(%a0)
	ori.l #2170880,20(%a0)
	ori.w #305,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #33,10(%a0)
	ori.w #305,14(%a0)
	ori.w #4624,18(%a0)
	ori.l #201472,20(%a0)
	ori.l #2170880,24(%a0)
	ori.w #305,28(%a0)
	ori.w #4624,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #305,18(%a0)
	ori.w #4624,22(%a0)
	ori.l #201472,24(%a0)
	ori.l #2170880,28(%a0)
	ori.w #305,(%a1)
	ori.w #4624,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #33,18(%a0)
	ori.w #305,22(%a0)
	ori.w #4624,26(%a0)
	ori.l #201472,28(%a0)
	ori.l #2170880,(%a1)
	ori.w #305,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #33,22(%a0)
	ori.w #305,26(%a0)
	ori.w #4624,30(%a0)
	ori.l #201472,(%a1)
	ori.l #2170880,4(%a1)
	ori.w #305,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #33,26(%a0)
	ori.w #305,30(%a0)
	ori.w #4624,2(%a1)
	ori.l #201472,4(%a1)
	ori.l #2170880,8(%a1)
	ori.w #305,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #305,2(%a1)
	ori.w #4624,6(%a1)
	ori.l #201472,8(%a1)
	ori.l #2170880,12(%a1)
	ori.w #305,16(%a1)
	ori.w #4624,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #33,2(%a1)
	ori.w #305,6(%a1)
	ori.w #4624,10(%a1)
	ori.l #201472,12(%a1)
	ori.l #2170880,16(%a1)
	ori.w #305,20(%a1)
	ori.w #4624,24(%a1)
	ori.w #4864,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #33,6(%a0)
	ori.w #305,10(%a0)
	ori.l #201232,12(%a0)
	ori.l #2167552,16(%a0)
	ori.l #19996672,20(%a0)
	ori.w #4624,24(%a0)
	ori.w #4864,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #33,10(%a0)
	ori.w #305,14(%a0)
	ori.l #201232,16(%a0)
	ori.l #2167552,20(%a0)
	ori.l #19996672,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #4864,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #33,14(%a0)
	ori.w #305,18(%a0)
	ori.l #201232,20(%a0)
	ori.l #2167552,24(%a0)
	ori.l #19996672,28(%a0)
	ori.w #4624,(%a1)
	ori.w #4864,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #33,18(%a0)
	ori.w #305,22(%a0)
	ori.l #201232,24(%a0)
	ori.l #2167552,28(%a0)
	ori.l #19996672,(%a1)
	ori.w #4624,4(%a1)
	ori.w #4864,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #33,22(%a0)
	ori.w #305,26(%a0)
	ori.l #201232,28(%a0)
	ori.l #2167552,(%a1)
	ori.l #19996672,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #4864,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #33,26(%a0)
	ori.w #305,30(%a0)
	ori.l #201232,(%a1)
	ori.l #2167552,4(%a1)
	ori.l #19996672,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #4864,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #33,30(%a0)
	ori.w #305,2(%a1)
	ori.l #201232,4(%a1)
	ori.l #2167552,8(%a1)
	ori.l #19996672,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #4864,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #33,2(%a1)
	ori.w #305,6(%a1)
	ori.l #201232,8(%a1)
	ori.l #2167552,12(%a1)
	ori.l #19996672,16(%a1)
	ori.w #4624,20(%a1)
	ori.w #4864,24(%a1)
	ori.w #8192,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #289,6(%a0)
	ori.w #4657,10(%a0)
	ori.l #201488,12(%a0)
	ori.l #18948096,16(%a0)
	ori.w #4657,20(%a0)
	ori.w #4880,24(%a0)
	ori.w #8192,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #289,10(%a0)
	ori.w #4657,14(%a0)
	ori.l #201488,16(%a0)
	ori.l #18948096,20(%a0)
	ori.w #4657,24(%a0)
	ori.w #4880,28(%a0)
	ori.w #8192,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #289,14(%a0)
	ori.w #4657,18(%a0)
	ori.l #201488,20(%a0)
	ori.l #18948096,24(%a0)
	ori.w #4657,28(%a0)
	ori.w #4880,(%a1)
	ori.w #8192,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #289,18(%a0)
	ori.w #4657,22(%a0)
	ori.l #201488,24(%a0)
	ori.l #18948096,28(%a0)
	ori.w #4657,(%a1)
	ori.w #4880,4(%a1)
	ori.w #8192,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #289,22(%a0)
	ori.w #4657,26(%a0)
	ori.l #201488,28(%a0)
	ori.l #18948096,(%a1)
	ori.w #4657,4(%a1)
	ori.w #4880,8(%a1)
	ori.w #8192,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #289,26(%a0)
	ori.w #4657,30(%a0)
	ori.l #201488,(%a1)
	ori.l #18948096,4(%a1)
	ori.w #4657,8(%a1)
	ori.w #4880,12(%a1)
	ori.w #8192,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #289,30(%a0)
	ori.w #4657,2(%a1)
	ori.l #201488,4(%a1)
	ori.l #18948096,8(%a1)
	ori.w #4657,12(%a1)
	ori.w #4880,16(%a1)
	ori.w #8192,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #289,2(%a1)
	ori.w #4657,6(%a1)
	ori.l #201488,8(%a1)
	ori.l #18948096,12(%a1)
	ori.w #4657,16(%a1)
	ori.w #4880,20(%a1)
	ori.w #8192,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #305,6(%a0)
	ori.l #201233,8(%a0)
	ori.l #2167552,12(%a0)
	ori.l #288432128,16(%a0)
	ori.w #4624,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #305,10(%a0)
	ori.l #201233,12(%a0)
	ori.l #2167552,16(%a0)
	ori.l #288432128,20(%a0)
	ori.w #4624,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,10(%a0)
	ori.w #305,14(%a0)
	ori.l #201233,16(%a0)
	ori.l #2167552,20(%a0)
	ori.l #288432128,24(%a0)
	ori.w #4624,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #305,18(%a0)
	ori.l #201233,20(%a0)
	ori.l #2167552,24(%a0)
	ori.l #288432128,28(%a0)
	ori.w #4624,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #305,22(%a0)
	ori.l #201233,24(%a0)
	ori.l #2167552,28(%a0)
	ori.l #288432128,(%a1)
	ori.w #4624,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #305,26(%a0)
	ori.l #201233,28(%a0)
	ori.l #2167552,(%a1)
	ori.l #288432128,4(%a1)
	ori.w #4624,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #305,30(%a0)
	ori.l #201233,(%a1)
	ori.l #2167552,4(%a1)
	ori.l #288432128,8(%a1)
	ori.w #4624,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #305,2(%a1)
	ori.l #201233,4(%a1)
	ori.l #2167552,8(%a1)
	ori.l #288432128,12(%a1)
	ori.w #4624,16(%a1)
	ori.w #8960,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #4401,6(%a0)
	ori.l #2298385,8(%a0)
	ori.l #288432896,12(%a0)
	ori.w #4625,16(%a0)
	ori.w #8960,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #4401,10(%a0)
	ori.l #2298385,12(%a0)
	ori.l #288432896,16(%a0)
	ori.w #4625,20(%a0)
	ori.w #8960,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #4401,14(%a0)
	ori.l #2298385,16(%a0)
	ori.l #288432896,20(%a0)
	ori.w #4625,24(%a0)
	ori.w #8960,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #4401,18(%a0)
	ori.l #2298385,20(%a0)
	ori.l #288432896,24(%a0)
	ori.w #4625,28(%a0)
	ori.w #8960,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #4401,22(%a0)
	ori.l #2298385,24(%a0)
	ori.l #288432896,28(%a0)
	ori.w #4625,(%a1)
	ori.w #8960,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #4401,26(%a0)
	ori.l #2298385,28(%a0)
	ori.l #288432896,(%a1)
	ori.w #4625,4(%a1)
	ori.w #8960,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #4401,30(%a0)
	ori.l #2298385,(%a1)
	ori.l #288432896,4(%a1)
	ori.w #4625,8(%a1)
	ori.w #8960,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #4401,2(%a1)
	ori.l #2298385,4(%a1)
	ori.l #288432896,8(%a1)
	ori.w #4625,12(%a1)
	ori.w #8960,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #291,2(%a0)
	ori.l #201265,4(%a0)
	ori.l #287380241,8(%a0)
	ori.l #305209344,12(%a0)
	ori.w #8976,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #291,6(%a0)
	ori.l #201265,8(%a0)
	ori.l #287380241,12(%a0)
	ori.l #305209344,16(%a0)
	ori.w #8976,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #291,10(%a0)
	ori.l #201265,12(%a0)
	ori.l #287380241,16(%a0)
	ori.l #305209344,20(%a0)
	ori.w #8976,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #291,14(%a0)
	ori.l #201265,16(%a0)
	ori.l #287380241,20(%a0)
	ori.l #305209344,24(%a0)
	ori.w #8976,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #291,18(%a0)
	ori.l #201265,20(%a0)
	ori.l #287380241,24(%a0)
	ori.l #305209344,28(%a0)
	ori.w #8976,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #291,22(%a0)
	ori.l #201265,24(%a0)
	ori.l #287380241,28(%a0)
	ori.l #305209344,(%a1)
	ori.w #8976,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #291,26(%a0)
	ori.l #201265,28(%a0)
	ori.l #287380241,(%a1)
	ori.l #305209344,4(%a1)
	ori.w #8976,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #291,30(%a0)
	ori.l #201265,(%a1)
	ori.l #287380241,4(%a1)
	ori.l #305209344,8(%a1)
	ori.w #8976,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,2(%a0)
	ori.l #287511089,4(%a0)
	ori.l #305210129,8(%a0)
	ori.w #8977,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,6(%a0)
	ori.l #287511089,8(%a0)
	ori.l #305210129,12(%a0)
	ori.w #8977,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,10(%a0)
	ori.l #287511089,12(%a0)
	ori.l #305210129,16(%a0)
	ori.w #8977,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,14(%a0)
	ori.l #287511089,16(%a0)
	ori.l #305210129,20(%a0)
	ori.w #8977,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,18(%a0)
	ori.l #287511089,20(%a0)
	ori.l #305210129,24(%a0)
	ori.w #8977,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,22(%a0)
	ori.l #287511089,24(%a0)
	ori.l #305210129,28(%a0)
	ori.w #8977,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,26(%a0)
	ori.l #287511089,28(%a0)
	ori.l #305210129,(%a1)
	ori.w #8977,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,30(%a0)
	ori.l #287511089,(%a1)
	ori.l #305210129,4(%a1)
	ori.w #8977,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,(%a0)
	ori.l #305205809,4(%a0)
	ori.l #588325649,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,4(%a0)
	ori.l #305205809,8(%a0)
	ori.l #588325649,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,8(%a0)
	ori.l #305205809,12(%a0)
	ori.l #588325649,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,12(%a0)
	ori.l #305205809,16(%a0)
	ori.l #588325649,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,16(%a0)
	ori.l #305205809,20(%a0)
	ori.l #588325649,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #287510819,20(%a0)
	ori.l #305205809,24(%a0)
	ori.l #588325649,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,24(%a0)
	ori.l #305205809,28(%a0)
	ori.l #588325649,(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #287510819,28(%a0)
	ori.l #305205809,(%a1)
	ori.l #588325649,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,(%a0)
	ori.l #305205539,4(%a0)
	ori.l #588321329,8(%a0)
	ori.w #8977,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,4(%a0)
	ori.l #305205539,8(%a0)
	ori.l #588321329,12(%a0)
	ori.w #8977,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,8(%a0)
	ori.l #305205539,12(%a0)
	ori.l #588321329,16(%a0)
	ori.w #8977,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,12(%a0)
	ori.l #305205539,16(%a0)
	ori.l #588321329,20(%a0)
	ori.w #8977,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4387,16(%a0)
	ori.l #305205539,20(%a0)
	ori.l #588321329,24(%a0)
	ori.w #8977,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,20(%a0)
	ori.l #305205539,24(%a0)
	ori.l #588321329,28(%a0)
	ori.w #8977,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,24(%a0)
	ori.l #305205539,28(%a0)
	ori.l #588321329,(%a1)
	ori.w #8977,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4387,28(%a0)
	ori.l #305205539,(%a1)
	ori.l #588321329,4(%a1)
	ori.w #8977,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,(%a0)
	ori.l #305336320,4(%a0)
	ori.l #588321059,8(%a0)
	ori.l #74289,12(%a0)
	ori.w #785,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,4(%a0)
	ori.l #305336320,8(%a0)
	ori.l #588321059,12(%a0)
	ori.l #74289,16(%a0)
	ori.w #785,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,8(%a0)
	ori.l #305336320,12(%a0)
	ori.l #588321059,16(%a0)
	ori.l #74289,20(%a0)
	ori.w #785,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4384,12(%a0)
	ori.l #305336320,16(%a0)
	ori.l #588321059,20(%a0)
	ori.l #74289,24(%a0)
	ori.w #785,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,16(%a0)
	ori.l #305336320,20(%a0)
	ori.l #588321059,24(%a0)
	ori.l #74289,28(%a0)
	ori.w #785,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,20(%a0)
	ori.l #305336320,24(%a0)
	ori.l #588321059,28(%a0)
	ori.l #74289,(%a1)
	ori.w #785,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,24(%a0)
	ori.l #305336320,28(%a0)
	ori.l #588321059,(%a1)
	ori.l #74289,4(%a1)
	ori.w #785,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4384,28(%a0)
	ori.l #305336320,(%a1)
	ori.l #588321059,4(%a1)
	ori.l #74289,8(%a1)
	ori.w #785,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4352,(%a0)
	ori.w #4643,4(%a0)
	ori.l #590418176,8(%a0)
	ori.l #1118755,12(%a0)
	ori.w #9009,18(%a0)
	ori.w #17,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4352,4(%a0)
	ori.w #4643,8(%a0)
	ori.l #590418176,12(%a0)
	ori.l #1118755,16(%a0)
	ori.w #9009,22(%a0)
	ori.w #17,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4352,8(%a0)
	ori.w #4643,12(%a0)
	ori.l #590418176,16(%a0)
	ori.l #1118755,20(%a0)
	ori.w #9009,26(%a0)
	ori.w #17,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,12(%a0)
	ori.w #4643,16(%a0)
	ori.l #590418176,20(%a0)
	ori.l #1118755,24(%a0)
	ori.w #9009,30(%a0)
	ori.w #17,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,16(%a0)
	ori.w #4643,20(%a0)
	ori.l #590418176,24(%a0)
	ori.l #1118755,28(%a0)
	ori.w #9009,2(%a1)
	ori.w #17,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,20(%a0)
	ori.w #4643,24(%a0)
	ori.l #590418176,28(%a0)
	ori.l #1118755,(%a1)
	ori.w #9009,6(%a1)
	ori.w #17,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,24(%a0)
	ori.w #4643,28(%a0)
	ori.l #590418176,(%a1)
	ori.l #1118755,4(%a1)
	ori.w #9009,10(%a1)
	ori.w #17,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,28(%a0)
	ori.w #4643,(%a1)
	ori.l #590418176,4(%a1)
	ori.l #1118755,8(%a1)
	ori.w #9009,14(%a1)
	ori.w #17,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4352,(%a0)
	ori.w #4640,4(%a0)
	ori.l #590548992,8(%a0)
	ori.l #1118464,12(%a0)
	ori.l #74275,16(%a0)
	ori.w #817,22(%a0)
	ori.w #17,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4352,4(%a0)
	ori.w #4640,8(%a0)
	ori.l #590548992,12(%a0)
	ori.l #1118464,16(%a0)
	ori.l #74275,20(%a0)
	ori.w #817,26(%a0)
	ori.w #17,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,8(%a0)
	ori.w #4640,12(%a0)
	ori.l #590548992,16(%a0)
	ori.l #1118464,20(%a0)
	ori.l #74275,24(%a0)
	ori.w #817,30(%a0)
	ori.w #17,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,12(%a0)
	ori.w #4640,16(%a0)
	ori.l #590548992,20(%a0)
	ori.l #1118464,24(%a0)
	ori.l #74275,28(%a0)
	ori.w #817,2(%a1)
	ori.w #17,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,16(%a0)
	ori.w #4640,20(%a0)
	ori.l #590548992,24(%a0)
	ori.l #1118464,28(%a0)
	ori.l #74275,(%a1)
	ori.w #817,6(%a1)
	ori.w #17,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,20(%a0)
	ori.w #4640,24(%a0)
	ori.l #590548992,28(%a0)
	ori.l #1118464,(%a1)
	ori.l #74275,4(%a1)
	ori.w #817,10(%a1)
	ori.w #17,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,24(%a0)
	ori.w #4640,28(%a0)
	ori.l #590548992,(%a1)
	ori.l #1118464,4(%a1)
	ori.l #74275,8(%a1)
	ori.w #817,14(%a1)
	ori.w #17,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4352,28(%a0)
	ori.w #4640,(%a1)
	ori.l #590548992,4(%a1)
	ori.l #1118464,8(%a1)
	ori.l #74275,12(%a1)
	ori.w #817,18(%a1)
	ori.w #17,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #4096,(%a0)
	ori.w #4384,4(%a0)
	ori.w #8755,8(%a0)
	ori.l #51449856,12(%a0)
	ori.l #69920,16(%a0)
	ori.w #8755,22(%a0)
	ori.w #785,26(%a0)
	ori.w #1,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4384,8(%a0)
	ori.w #8755,12(%a0)
	ori.l #51449856,16(%a0)
	ori.l #69920,20(%a0)
	ori.w #8755,26(%a0)
	ori.w #785,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4384,12(%a0)
	ori.w #8755,16(%a0)
	ori.l #51449856,20(%a0)
	ori.l #69920,24(%a0)
	ori.w #8755,30(%a0)
	ori.w #785,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4384,16(%a0)
	ori.w #8755,20(%a0)
	ori.l #51449856,24(%a0)
	ori.l #69920,28(%a0)
	ori.w #8755,2(%a1)
	ori.w #785,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4384,20(%a0)
	ori.w #8755,24(%a0)
	ori.l #51449856,28(%a0)
	ori.l #69920,(%a1)
	ori.w #8755,6(%a1)
	ori.w #785,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4384,24(%a0)
	ori.w #8755,28(%a0)
	ori.l #51449856,(%a1)
	ori.l #69920,4(%a1)
	ori.w #8755,10(%a1)
	ori.w #785,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4384,28(%a0)
	ori.w #8755,(%a1)
	ori.l #51449856,4(%a1)
	ori.l #69920,8(%a1)
	ori.w #8755,14(%a1)
	ori.w #785,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4384,(%a1)
	ori.w #8755,4(%a1)
	ori.l #51449856,8(%a1)
	ori.l #69920,12(%a1)
	ori.w #8755,18(%a1)
	ori.w #785,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #4352,4(%a0)
	ori.w #8736,8(%a0)
	ori.l #53678080,12(%a0)
	ori.l #1118464,16(%a0)
	ori.l #74272,20(%a0)
	ori.w #819,26(%a0)
	ori.w #17,30(%a0)
	ori.w #1,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4352,8(%a0)
	ori.w #8736,12(%a0)
	ori.l #53678080,16(%a0)
	ori.l #1118464,20(%a0)
	ori.l #74272,24(%a0)
	ori.w #819,30(%a0)
	ori.w #17,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4352,12(%a0)
	ori.w #8736,16(%a0)
	ori.l #53678080,20(%a0)
	ori.l #1118464,24(%a0)
	ori.l #74272,28(%a0)
	ori.w #819,2(%a1)
	ori.w #17,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4352,16(%a0)
	ori.w #8736,20(%a0)
	ori.l #53678080,24(%a0)
	ori.l #1118464,28(%a0)
	ori.l #74272,(%a1)
	ori.w #819,6(%a1)
	ori.w #17,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4352,20(%a0)
	ori.w #8736,24(%a0)
	ori.l #53678080,28(%a0)
	ori.l #1118464,(%a1)
	ori.l #74272,4(%a1)
	ori.w #819,10(%a1)
	ori.w #17,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4352,24(%a0)
	ori.w #8736,28(%a0)
	ori.l #53678080,(%a1)
	ori.l #1118464,4(%a1)
	ori.l #74272,8(%a1)
	ori.w #819,14(%a1)
	ori.w #17,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4352,28(%a0)
	ori.w #8736,(%a1)
	ori.l #53678080,4(%a1)
	ori.l #1118464,8(%a1)
	ori.l #74272,12(%a1)
	ori.w #819,18(%a1)
	ori.w #17,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4352,(%a1)
	ori.w #8736,4(%a1)
	ori.l #53678080,8(%a1)
	ori.l #1118464,12(%a1)
	ori.l #74272,16(%a1)
	ori.w #819,22(%a1)
	ori.w #17,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,(%a0)
	ori.w #4352,4(%a0)
	ori.w #8736,8(%a0)
	ori.w #819,12(%a0)
	ori.l #1118208,16(%a0)
	ori.l #69888,20(%a0)
	ori.w #8736,26(%a0)
	ori.w #819,30(%a0)
	ori.w #17,2(%a1)
	ori.w #1,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,4(%a0)
	ori.w #4352,8(%a0)
	ori.w #8736,12(%a0)
	ori.w #819,16(%a0)
	ori.l #1118208,20(%a0)
	ori.l #69888,24(%a0)
	ori.w #8736,30(%a0)
	ori.w #819,2(%a1)
	ori.w #17,6(%a1)
	ori.w #1,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,8(%a0)
	ori.w #4352,12(%a0)
	ori.w #8736,16(%a0)
	ori.w #819,20(%a0)
	ori.l #1118208,24(%a0)
	ori.l #69888,28(%a0)
	ori.w #8736,2(%a1)
	ori.w #819,6(%a1)
	ori.w #17,10(%a1)
	ori.w #1,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,12(%a0)
	ori.w #4352,16(%a0)
	ori.w #8736,20(%a0)
	ori.w #819,24(%a0)
	ori.l #1118208,28(%a0)
	ori.l #69888,(%a1)
	ori.w #8736,6(%a1)
	ori.w #819,10(%a1)
	ori.w #17,14(%a1)
	ori.w #1,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,16(%a0)
	ori.w #4352,20(%a0)
	ori.w #8736,24(%a0)
	ori.w #819,28(%a0)
	ori.l #1118208,(%a1)
	ori.l #69888,4(%a1)
	ori.w #8736,10(%a1)
	ori.w #819,14(%a1)
	ori.w #17,18(%a1)
	ori.w #1,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,20(%a0)
	ori.w #4352,24(%a0)
	ori.w #8736,28(%a0)
	ori.w #819,(%a1)
	ori.l #1118208,4(%a1)
	ori.l #69888,8(%a1)
	ori.w #8736,14(%a1)
	ori.w #819,18(%a1)
	ori.w #17,22(%a1)
	ori.w #1,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,24(%a0)
	ori.w #4352,28(%a0)
	ori.w #8736,(%a1)
	ori.w #819,4(%a1)
	ori.l #1118208,8(%a1)
	ori.l #69888,12(%a1)
	ori.w #8736,18(%a1)
	ori.w #819,22(%a1)
	ori.w #17,26(%a1)
	ori.w #1,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
thicksf1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4096,28(%a0)
	ori.w #4352,(%a1)
	ori.w #8736,4(%a1)
	ori.w #819,8(%a1)
	ori.l #1118208,12(%a1)
	ori.l #69888,16(%a1)
	ori.w #8736,22(%a1)
	ori.w #819,26(%a1)
	ori.w #17,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.w #1110,2(%a1)
	ori.w #22096,6(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #69,2(%a1)
	ori.w #1381,6(%a1)
	ori.w #25920,10(%a1)
	ori.l #345344,12(%a1)
	ori.l #4546560,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	ori.w #24576,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #1110,2(%a1)
	ori.w #22096,6(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #4546560,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.w #1349,28(%a0)
	ori.w #24576,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #22016,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.l #345344,28(%a0)
	ori.w #17760,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #1110,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #1349,30(%a0)
	ori.l #4546560,(%a1)
	ori.w #1381,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #84,30(%a0)
	ori.l #284160,(%a1)
	ori.l #5656576,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #17760,2(%a1)
	ori.l #353536,4(%a1)
	ori.l #414720,8(%a1)
	ori.l #5525504,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.l #414720,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.l #4546560,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.l #284160,(%a1)
	ori.l #353536,4(%a1)
	ori.l #6635520,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.l #4546560,(%a1)
	ori.l #5656576,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #1110,(%a1)
	ori.w #1381,4(%a1)
	ori.w #1620,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #17760,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #17760,16(%a0)
	ori.w #22096,20(%a0)
	ori.w #25920,24(%a0)
	ori.w #21584,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #21584,12(%a0)
	ori.w #1110,16(%a0)
	ori.w #1381,20(%a0)
	ori.w #1620,24(%a0)
	ori.w #1349,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #25920,8(%a0)
	ori.w #1349,12(%a0)
	ori.w #1110,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #6635520,24(%a0)
	ori.l #5525504,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #353536,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #1620,8(%a0)
	ori.w #1349,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #5656576,20(%a0)
	ori.l #414720,24(%a0)
	ori.l #345344,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.l #353536,20(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #24576,16(%a1)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #5,22(%a0)
	ori.w #16384,8(%a1)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #5,14(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #22096,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #4546560,16(%a0)
	ori.l #353536,20(%a0)
	ori.w #25920,26(%a0)
	ori.w #21584,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1110,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #84,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #284160,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #24576,(%a1)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #5,6(%a0)
	ori.w #22016,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.w #1620,8(%a0)
	ori.l #5525504,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #25920,26(%a0)
	ori.w #1349,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #20480,20(%a1)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #6,26(%a0)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #20480,4(%a1)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #6,10(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.l #284160,16(%a0)
	ori.w #22096,22(%a0)
	ori.w #1620,26(%a0)
	ori.w #84,30(%a0)
	ori.w #20480,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #20480,12(%a1)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #4,18(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #1620,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.w #25920,26(%a1)
	ori.w #1349,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,(%a0)
	ori.w #1381,4(%a0)
	ori.l #6635520,8(%a0)
	ori.l #345344,12(%a0)
	ori.w #17760,18(%a0)
	ori.w #1381,22(%a0)
	ori.w #101,26(%a0)
	ori.w #5,30(%a0)
	ori.w #16384,24(%a1)
	ori.w #17664,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,(%a0)
	ori.l #5656576,4(%a0)
	ori.l #414720,8(%a0)
	ori.w #21584,14(%a0)
	ori.w #1110,18(%a0)
	ori.w #86,22(%a0)
	ori.w #6,26(%a0)
	ori.w #20480,20(%a1)
	ori.w #21504,24(%a1)
	ori.w #21584,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #4546560,(%a0)
	ori.l #353536,4(%a0)
	ori.w #25920,10(%a0)
	ori.w #1349,14(%a0)
	ori.w #69,18(%a0)
	ori.w #5,22(%a0)
	ori.w #24576,16(%a1)
	ori.w #25856,20(%a1)
	ori.w #25920,24(%a1)
	ori.w #1349,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #284160,(%a0)
	ori.w #22096,6(%a0)
	ori.w #1620,10(%a0)
	ori.w #84,14(%a0)
	ori.w #4,18(%a0)
	ori.w #20480,12(%a1)
	ori.w #22016,16(%a1)
	ori.w #22096,20(%a1)
	ori.w #1620,24(%a1)
	ori.l #5525504,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,2(%a0)
	ori.w #1381,6(%a0)
	ori.w #101,10(%a0)
	ori.w #5,14(%a0)
	ori.w #16384,8(%a1)
	ori.w #17664,12(%a1)
	ori.w #17760,16(%a1)
	ori.w #1381,20(%a1)
	ori.l #6635520,24(%a1)
	ori.l #345344,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1110,2(%a0)
	ori.w #86,6(%a0)
	ori.w #6,10(%a0)
	ori.w #20480,4(%a1)
	ori.w #21504,8(%a1)
	ori.w #21584,12(%a1)
	ori.w #1110,16(%a1)
	ori.l #5656576,20(%a1)
	ori.l #414720,24(%a1)
	ori.w #21584,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #69,2(%a0)
	ori.w #5,6(%a0)
	ori.w #24576,(%a1)
	ori.w #25856,4(%a1)
	ori.w #25920,8(%a1)
	ori.w #1349,12(%a1)
	ori.l #4546560,16(%a1)
	ori.l #353536,20(%a1)
	ori.w #25920,26(%a1)
	ori.w #1349,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #4,2(%a0)
	ori.w #22016,(%a1)
	ori.w #22096,4(%a1)
	ori.w #1620,8(%a1)
	ori.l #5525504,12(%a1)
	ori.l #284160,16(%a1)
	ori.w #22096,22(%a1)
	ori.w #1620,26(%a1)
	ori.w #84,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
goldsf1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,2(%a0)
	ori.w #100,6(%a0)
	ori.w #1365,10(%a0)
	ori.w #17984,14(%a0)
	ori.l #349440,16(%a0)
	ori.l #6578176,20(%a0)
	ori.w #1365,24(%a0)
	ori.w #17984,28(%a0)
	ori.w #21760,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #100,10(%a0)
	ori.w #1365,14(%a0)
	ori.w #17984,18(%a0)
	ori.l #349440,20(%a0)
	ori.l #6578176,24(%a0)
	ori.w #1365,28(%a0)
	ori.w #17984,(%a1)
	ori.w #21760,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #100,14(%a0)
	ori.w #1365,18(%a0)
	ori.w #17984,22(%a0)
	ori.l #349440,24(%a0)
	ori.l #6578176,28(%a0)
	ori.w #1365,(%a1)
	ori.w #17984,4(%a1)
	ori.w #21760,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #100,18(%a0)
	ori.w #1365,22(%a0)
	ori.w #17984,26(%a0)
	ori.l #349440,28(%a0)
	ori.l #6578176,(%a1)
	ori.w #1365,4(%a1)
	ori.w #17984,8(%a1)
	ori.w #21760,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #100,22(%a0)
	ori.w #1365,26(%a0)
	ori.w #17984,30(%a0)
	ori.l #349440,(%a1)
	ori.l #6578176,4(%a1)
	ori.w #1365,8(%a1)
	ori.w #17984,12(%a1)
	ori.w #21760,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #100,26(%a0)
	ori.w #1365,30(%a0)
	ori.w #17984,2(%a1)
	ori.l #349440,4(%a1)
	ori.l #6578176,8(%a1)
	ori.w #1365,12(%a1)
	ori.w #17984,16(%a1)
	ori.w #21760,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #100,30(%a0)
	ori.w #1365,2(%a1)
	ori.w #17984,6(%a1)
	ori.l #349440,8(%a1)
	ori.l #6578176,12(%a1)
	ori.w #1365,16(%a1)
	ori.w #17984,20(%a1)
	ori.w #21760,24(%a1)
	ori.w #24576,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #100,2(%a1)
	ori.w #1365,6(%a1)
	ori.w #17984,10(%a1)
	ori.l #349440,12(%a1)
	ori.l #6578176,16(%a1)
	ori.w #1365,20(%a1)
	ori.w #17984,24(%a1)
	ori.w #21760,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,2(%a0)
	ori.w #100,6(%a0)
	ori.w #1365,10(%a0)
	ori.l #345664,12(%a0)
	ori.l #6575360,16(%a0)
	ori.l #89481216,20(%a0)
	ori.w #17984,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #24576,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #100,10(%a0)
	ori.w #1365,14(%a0)
	ori.l #345664,16(%a0)
	ori.l #6575360,20(%a0)
	ori.l #89481216,24(%a0)
	ori.w #17984,28(%a0)
	ori.w #21760,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #100,14(%a0)
	ori.w #1365,18(%a0)
	ori.l #345664,20(%a0)
	ori.l #6575360,24(%a0)
	ori.l #89481216,28(%a0)
	ori.w #17984,(%a1)
	ori.w #21760,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #100,18(%a0)
	ori.w #1365,22(%a0)
	ori.l #345664,24(%a0)
	ori.l #6575360,28(%a0)
	ori.l #89481216,(%a1)
	ori.w #17984,4(%a1)
	ori.w #21760,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #100,22(%a0)
	ori.w #1365,26(%a0)
	ori.l #345664,28(%a0)
	ori.l #6575360,(%a1)
	ori.l #89481216,4(%a1)
	ori.w #17984,8(%a1)
	ori.w #21760,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #100,26(%a0)
	ori.w #1365,30(%a0)
	ori.l #345664,(%a1)
	ori.l #6575360,4(%a1)
	ori.l #89481216,8(%a1)
	ori.w #17984,12(%a1)
	ori.w #21760,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #100,30(%a0)
	ori.w #1365,2(%a1)
	ori.l #345664,4(%a1)
	ori.l #6575360,8(%a1)
	ori.l #89481216,12(%a1)
	ori.w #17984,16(%a1)
	ori.w #21760,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #100,2(%a1)
	ori.w #1365,6(%a1)
	ori.l #345664,8(%a1)
	ori.l #6575360,12(%a1)
	ori.l #89481216,16(%a1)
	ori.w #17984,20(%a1)
	ori.w #21760,24(%a1)
	ori.w #24576,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #5,2(%a0)
	ori.w #1380,6(%a0)
	ori.w #18005,10(%a0)
	ori.l #349504,12(%a0)
	ori.l #90464256,16(%a0)
	ori.w #18005,20(%a0)
	ori.w #21824,24(%a0)
	ori.w #24576,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,6(%a0)
	ori.w #1380,10(%a0)
	ori.w #18005,14(%a0)
	ori.l #349504,16(%a0)
	ori.l #90464256,20(%a0)
	ori.w #18005,24(%a0)
	ori.w #21824,28(%a0)
	ori.w #24576,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,10(%a0)
	ori.w #1380,14(%a0)
	ori.w #18005,18(%a0)
	ori.l #349504,20(%a0)
	ori.l #90464256,24(%a0)
	ori.w #18005,28(%a0)
	ori.w #21824,(%a1)
	ori.w #24576,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,14(%a0)
	ori.w #1380,18(%a0)
	ori.w #18005,22(%a0)
	ori.l #349504,24(%a0)
	ori.l #90464256,28(%a0)
	ori.w #18005,(%a1)
	ori.w #21824,4(%a1)
	ori.w #24576,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,18(%a0)
	ori.w #1380,22(%a0)
	ori.w #18005,26(%a0)
	ori.l #349504,28(%a0)
	ori.l #90464256,(%a1)
	ori.w #18005,4(%a1)
	ori.w #21824,8(%a1)
	ori.w #24576,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,22(%a0)
	ori.w #1380,26(%a0)
	ori.w #18005,30(%a0)
	ori.l #349504,(%a1)
	ori.l #90464256,4(%a1)
	ori.w #18005,8(%a1)
	ori.w #21824,12(%a1)
	ori.w #24576,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,26(%a0)
	ori.w #1380,30(%a0)
	ori.w #18005,2(%a1)
	ori.l #349504,4(%a1)
	ori.l #90464256,8(%a1)
	ori.w #18005,12(%a1)
	ori.w #21824,16(%a1)
	ori.w #24576,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #5,30(%a0)
	ori.w #1380,2(%a1)
	ori.w #18005,6(%a1)
	ori.l #349504,8(%a1)
	ori.l #90464256,12(%a1)
	ori.w #18005,16(%a1)
	ori.w #21824,20(%a1)
	ori.w #24576,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #101,2(%a0)
	ori.w #1364,6(%a0)
	ori.l #345669,8(%a0)
	ori.l #6575360,12(%a0)
	ori.l #1163223040,16(%a0)
	ori.w #22080,20(%a0)
	ori.w #25856,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #101,6(%a0)
	ori.w #1364,10(%a0)
	ori.l #345669,12(%a0)
	ori.l #6575360,16(%a0)
	ori.l #1163223040,20(%a0)
	ori.w #22080,24(%a0)
	ori.w #25856,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,10(%a0)
	ori.w #1364,14(%a0)
	ori.l #345669,16(%a0)
	ori.l #6575360,20(%a0)
	ori.l #1163223040,24(%a0)
	ori.w #22080,28(%a0)
	ori.w #25856,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,14(%a0)
	ori.w #1364,18(%a0)
	ori.l #345669,20(%a0)
	ori.l #6575360,24(%a0)
	ori.l #1163223040,28(%a0)
	ori.w #22080,(%a1)
	ori.w #25856,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,18(%a0)
	ori.w #1364,22(%a0)
	ori.l #345669,24(%a0)
	ori.l #6575360,28(%a0)
	ori.l #1163223040,(%a1)
	ori.w #22080,4(%a1)
	ori.w #25856,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,22(%a0)
	ori.w #1364,26(%a0)
	ori.l #345669,28(%a0)
	ori.l #6575360,(%a1)
	ori.l #1163223040,4(%a1)
	ori.w #22080,8(%a1)
	ori.w #25856,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,26(%a0)
	ori.w #1364,30(%a0)
	ori.l #345669,(%a1)
	ori.l #6575360,4(%a1)
	ori.l #1163223040,8(%a1)
	ori.w #22080,12(%a1)
	ori.w #25856,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,30(%a0)
	ori.w #1364,2(%a1)
	ori.l #345669,4(%a1)
	ori.l #6575360,8(%a1)
	ori.l #1163223040,12(%a1)
	ori.w #22080,16(%a1)
	ori.w #25856,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #101,2(%a0)
	ori.w #17748,6(%a0)
	ori.l #6641221,8(%a0)
	ori.l #1163158784,12(%a0)
	ori.w #22085,16(%a0)
	ori.w #25856,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #101,6(%a0)
	ori.w #17748,10(%a0)
	ori.l #6641221,12(%a0)
	ori.l #1163158784,16(%a0)
	ori.w #22085,20(%a0)
	ori.w #25856,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #101,10(%a0)
	ori.w #17748,14(%a0)
	ori.l #6641221,16(%a0)
	ori.l #1163158784,20(%a0)
	ori.w #22085,24(%a0)
	ori.w #25856,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,14(%a0)
	ori.w #17748,18(%a0)
	ori.l #6641221,20(%a0)
	ori.l #1163158784,24(%a0)
	ori.w #22085,28(%a0)
	ori.w #25856,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,18(%a0)
	ori.w #17748,22(%a0)
	ori.l #6641221,24(%a0)
	ori.l #1163158784,28(%a0)
	ori.w #22085,(%a1)
	ori.w #25856,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,22(%a0)
	ori.w #17748,26(%a0)
	ori.l #6641221,28(%a0)
	ori.l #1163158784,(%a1)
	ori.w #22085,4(%a1)
	ori.w #25856,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,26(%a0)
	ori.w #17748,30(%a0)
	ori.l #6641221,(%a1)
	ori.l #1163158784,4(%a1)
	ori.w #22085,8(%a1)
	ori.w #25856,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #101,30(%a0)
	ori.w #17748,2(%a1)
	ori.l #6641221,4(%a1)
	ori.l #1163158784,8(%a1)
	ori.w #22085,12(%a1)
	ori.w #25856,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1381,2(%a0)
	ori.l #345684,4(%a0)
	ori.l #1164203333,8(%a0)
	ori.l #1448435712,12(%a0)
	ori.w #25920,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1381,6(%a0)
	ori.l #345684,8(%a0)
	ori.l #1164203333,12(%a0)
	ori.l #1448435712,16(%a0)
	ori.w #25920,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1381,10(%a0)
	ori.l #345684,12(%a0)
	ori.l #1164203333,16(%a0)
	ori.l #1448435712,20(%a0)
	ori.w #25920,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #1381,14(%a0)
	ori.l #345684,16(%a0)
	ori.l #1164203333,20(%a0)
	ori.l #1448435712,24(%a0)
	ori.w #25920,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1381,18(%a0)
	ori.l #345684,20(%a0)
	ori.l #1164203333,24(%a0)
	ori.l #1448435712,28(%a0)
	ori.w #25920,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1381,22(%a0)
	ori.l #345684,24(%a0)
	ori.l #1164203333,28(%a0)
	ori.l #1448435712,(%a1)
	ori.w #25920,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1381,26(%a0)
	ori.l #345684,28(%a0)
	ori.l #1164203333,(%a1)
	ori.l #1448435712,4(%a1)
	ori.w #25920,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #1381,30(%a0)
	ori.l #345684,(%a1)
	ori.l #1164203333,4(%a1)
	ori.l #1448435712,8(%a1)
	ori.w #25920,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,2(%a0)
	ori.l #1164269140,4(%a0)
	ori.l #1448371525,8(%a0)
	ori.w #25925,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,6(%a0)
	ori.l #1164269140,8(%a0)
	ori.l #1448371525,12(%a0)
	ori.w #25925,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,10(%a0)
	ori.l #1164269140,12(%a0)
	ori.l #1448371525,16(%a0)
	ori.w #25925,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,14(%a0)
	ori.l #1164269140,16(%a0)
	ori.l #1448371525,20(%a0)
	ori.w #25925,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,18(%a0)
	ori.l #1164269140,20(%a0)
	ori.l #1448371525,24(%a0)
	ori.w #25925,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,22(%a0)
	ori.l #1164269140,24(%a0)
	ori.l #1448371525,28(%a0)
	ori.w #25925,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,26(%a0)
	ori.l #1164269140,28(%a0)
	ori.l #1448371525,(%a1)
	ori.w #25925,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,30(%a0)
	ori.l #1164269140,(%a1)
	ori.l #1448371525,4(%a1)
	ori.w #25925,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,(%a0)
	ori.l #1448367700,4(%a0)
	ori.l #1699046725,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,4(%a0)
	ori.l #1448367700,8(%a0)
	ori.l #1699046725,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,8(%a0)
	ori.l #1448367700,12(%a0)
	ori.l #1699046725,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,12(%a0)
	ori.l #1448367700,16(%a0)
	ori.l #1699046725,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,16(%a0)
	ori.l #1448367700,20(%a0)
	ori.l #1699046725,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #1164264805,20(%a0)
	ori.l #1448367700,24(%a0)
	ori.l #1699046725,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,24(%a0)
	ori.l #1448367700,28(%a0)
	ori.l #1699046725,(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #1164264805,28(%a0)
	ori.l #1448367700,(%a1)
	ori.l #1699046725,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,(%a0)
	ori.l #1448363365,4(%a0)
	ori.l #1699042900,8(%a0)
	ori.w #25925,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,4(%a0)
	ori.l #1448363365,8(%a0)
	ori.l #1699042900,12(%a0)
	ori.w #25925,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,8(%a0)
	ori.l #1448363365,12(%a0)
	ori.l #1699042900,16(%a0)
	ori.w #25925,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,12(%a0)
	ori.l #1448363365,16(%a0)
	ori.l #1699042900,20(%a0)
	ori.w #25925,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17765,16(%a0)
	ori.l #1448363365,20(%a0)
	ori.l #1699042900,24(%a0)
	ori.w #25925,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,20(%a0)
	ori.l #1448363365,24(%a0)
	ori.l #1699042900,28(%a0)
	ori.w #25925,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,24(%a0)
	ori.l #1448363365,28(%a0)
	ori.l #1699042900,(%a1)
	ori.w #25925,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17765,28(%a0)
	ori.l #1448363365,(%a1)
	ori.l #1699042900,4(%a1)
	ori.w #25925,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,(%a0)
	ori.l #1448427520,4(%a0)
	ori.l #1698977125,8(%a0)
	ori.l #353876,12(%a0)
	ori.w #1349,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,4(%a0)
	ori.l #1448427520,8(%a0)
	ori.l #1698977125,12(%a0)
	ori.l #353876,16(%a0)
	ori.w #1349,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,8(%a0)
	ori.l #1448427520,12(%a0)
	ori.l #1698977125,16(%a0)
	ori.l #353876,20(%a0)
	ori.w #1349,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17760,12(%a0)
	ori.l #1448427520,16(%a0)
	ori.l #1698977125,20(%a0)
	ori.l #353876,24(%a0)
	ori.w #1349,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,16(%a0)
	ori.l #1448427520,20(%a0)
	ori.l #1698977125,24(%a0)
	ori.l #353876,28(%a0)
	ori.w #1349,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,20(%a0)
	ori.l #1448427520,24(%a0)
	ori.l #1698977125,28(%a0)
	ori.l #353876,(%a1)
	ori.w #1349,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,24(%a0)
	ori.l #1448427520,28(%a0)
	ori.l #1698977125,(%a1)
	ori.l #353876,4(%a1)
	ori.w #1349,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17760,28(%a0)
	ori.l #1448427520,(%a1)
	ori.l #1698977125,4(%a1)
	ori.l #353876,8(%a1)
	ori.w #1349,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17664,(%a0)
	ori.w #22117,4(%a0)
	ori.l #1700021504,8(%a0)
	ori.l #4544101,12(%a0)
	ori.w #25940,18(%a0)
	ori.w #69,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17664,4(%a0)
	ori.w #22117,8(%a0)
	ori.l #1700021504,12(%a0)
	ori.l #4544101,16(%a0)
	ori.w #25940,22(%a0)
	ori.w #69,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17664,8(%a0)
	ori.w #22117,12(%a0)
	ori.l #1700021504,16(%a0)
	ori.l #4544101,20(%a0)
	ori.w #25940,26(%a0)
	ori.w #69,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,12(%a0)
	ori.w #22117,16(%a0)
	ori.l #1700021504,20(%a0)
	ori.l #4544101,24(%a0)
	ori.w #25940,30(%a0)
	ori.w #69,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,16(%a0)
	ori.w #22117,20(%a0)
	ori.l #1700021504,24(%a0)
	ori.l #4544101,28(%a0)
	ori.w #25940,2(%a1)
	ori.w #69,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,20(%a0)
	ori.w #22117,24(%a0)
	ori.l #1700021504,28(%a0)
	ori.l #4544101,(%a1)
	ori.w #25940,6(%a1)
	ori.w #69,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,24(%a0)
	ori.w #22117,28(%a0)
	ori.l #1700021504,(%a1)
	ori.l #4544101,4(%a1)
	ori.w #25940,10(%a1)
	ori.w #69,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,28(%a0)
	ori.w #22117,(%a1)
	ori.l #1700021504,4(%a1)
	ori.l #4544101,8(%a1)
	ori.w #25940,14(%a1)
	ori.w #69,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17664,(%a0)
	ori.w #22112,4(%a0)
	ori.l #1700085760,8(%a0)
	ori.l #4478208,12(%a0)
	ori.l #353893,16(%a0)
	ori.w #1364,22(%a0)
	ori.w #69,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #17664,4(%a0)
	ori.w #22112,8(%a0)
	ori.l #1700085760,12(%a0)
	ori.l #4478208,16(%a0)
	ori.l #353893,20(%a0)
	ori.w #1364,26(%a0)
	ori.w #69,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,8(%a0)
	ori.w #22112,12(%a0)
	ori.l #1700085760,16(%a0)
	ori.l #4478208,20(%a0)
	ori.l #353893,24(%a0)
	ori.w #1364,30(%a0)
	ori.w #69,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,12(%a0)
	ori.w #22112,16(%a0)
	ori.l #1700085760,20(%a0)
	ori.l #4478208,24(%a0)
	ori.l #353893,28(%a0)
	ori.w #1364,2(%a1)
	ori.w #69,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,16(%a0)
	ori.w #22112,20(%a0)
	ori.l #1700085760,24(%a0)
	ori.l #4478208,28(%a0)
	ori.l #353893,(%a1)
	ori.w #1364,6(%a1)
	ori.w #69,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,20(%a0)
	ori.w #22112,24(%a0)
	ori.l #1700085760,28(%a0)
	ori.l #4478208,(%a1)
	ori.l #353893,4(%a1)
	ori.w #1364,10(%a1)
	ori.w #69,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,24(%a0)
	ori.w #22112,28(%a0)
	ori.l #1700085760,(%a1)
	ori.l #4478208,4(%a1)
	ori.l #353893,8(%a1)
	ori.w #1364,14(%a1)
	ori.w #69,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #17664,28(%a0)
	ori.w #22112,(%a1)
	ori.l #1700085760,4(%a1)
	ori.l #4478208,8(%a1)
	ori.l #353893,12(%a1)
	ori.w #1364,18(%a1)
	ori.w #69,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #16384,(%a0)
	ori.w #21856,4(%a0)
	ori.w #26197,8(%a0)
	ori.l #88358912,12(%a0)
	ori.l #349536,16(%a0)
	ori.w #26197,22(%a0)
	ori.w #1348,26(%a0)
	ori.w #5,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21856,8(%a0)
	ori.w #26197,12(%a0)
	ori.l #88358912,16(%a0)
	ori.l #349536,20(%a0)
	ori.w #26197,26(%a0)
	ori.w #1348,30(%a0)
	ori.w #5,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21856,12(%a0)
	ori.w #26197,16(%a0)
	ori.l #88358912,20(%a0)
	ori.l #349536,24(%a0)
	ori.w #26197,30(%a0)
	ori.w #1348,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21856,16(%a0)
	ori.w #26197,20(%a0)
	ori.l #88358912,24(%a0)
	ori.l #349536,28(%a0)
	ori.w #26197,2(%a1)
	ori.w #1348,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21856,20(%a0)
	ori.w #26197,24(%a0)
	ori.l #88358912,28(%a0)
	ori.l #349536,(%a1)
	ori.w #26197,6(%a1)
	ori.w #1348,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21856,24(%a0)
	ori.w #26197,28(%a0)
	ori.l #88358912,(%a1)
	ori.l #349536,4(%a1)
	ori.w #26197,10(%a1)
	ori.w #1348,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21856,28(%a0)
	ori.w #26197,(%a1)
	ori.l #88358912,4(%a1)
	ori.l #349536,8(%a1)
	ori.w #26197,14(%a1)
	ori.w #1348,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21856,(%a1)
	ori.w #26197,4(%a1)
	ori.l #88358912,8(%a1)
	ori.l #349536,12(%a1)
	ori.w #26197,18(%a1)
	ori.w #1348,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,(%a0)
	ori.w #21760,4(%a0)
	ori.w #26208,8(%a0)
	ori.l #89473024,12(%a0)
	ori.l #4478208,16(%a0)
	ori.l #353888,20(%a0)
	ori.w #1365,26(%a0)
	ori.w #68,30(%a0)
	ori.w #5,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21760,8(%a0)
	ori.w #26208,12(%a0)
	ori.l #89473024,16(%a0)
	ori.l #4478208,20(%a0)
	ori.l #353888,24(%a0)
	ori.w #1365,30(%a0)
	ori.w #68,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21760,12(%a0)
	ori.w #26208,16(%a0)
	ori.l #89473024,20(%a0)
	ori.l #4478208,24(%a0)
	ori.l #353888,28(%a0)
	ori.w #1365,2(%a1)
	ori.w #68,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21760,16(%a0)
	ori.w #26208,20(%a0)
	ori.l #89473024,24(%a0)
	ori.l #4478208,28(%a0)
	ori.l #353888,(%a1)
	ori.w #1365,6(%a1)
	ori.w #68,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21760,20(%a0)
	ori.w #26208,24(%a0)
	ori.l #89473024,28(%a0)
	ori.l #4478208,(%a1)
	ori.l #353888,4(%a1)
	ori.w #1365,10(%a1)
	ori.w #68,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21760,24(%a0)
	ori.w #26208,28(%a0)
	ori.l #89473024,(%a1)
	ori.l #4478208,4(%a1)
	ori.l #353888,8(%a1)
	ori.w #1365,14(%a1)
	ori.w #68,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #26208,(%a1)
	ori.l #89473024,4(%a1)
	ori.l #4478208,8(%a1)
	ori.l #353888,12(%a1)
	ori.w #1365,18(%a1)
	ori.w #68,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21760,(%a1)
	ori.w #26208,4(%a1)
	ori.l #89473024,8(%a1)
	ori.l #4478208,12(%a1)
	ori.l #353888,16(%a1)
	ori.w #1365,22(%a1)
	ori.w #68,26(%a1)
	ori.w #5,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,(%a0)
	ori.w #21760,4(%a0)
	ori.w #26208,8(%a0)
	ori.w #1365,12(%a0)
	ori.l #4472832,16(%a0)
	ori.l #349440,20(%a0)
	ori.w #26208,26(%a0)
	ori.w #1365,30(%a0)
	ori.w #68,2(%a1)
	ori.w #5,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,4(%a0)
	ori.w #21760,8(%a0)
	ori.w #26208,12(%a0)
	ori.w #1365,16(%a0)
	ori.l #4472832,20(%a0)
	ori.l #349440,24(%a0)
	ori.w #26208,30(%a0)
	ori.w #1365,2(%a1)
	ori.w #68,6(%a1)
	ori.w #5,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,8(%a0)
	ori.w #21760,12(%a0)
	ori.w #26208,16(%a0)
	ori.w #1365,20(%a0)
	ori.l #4472832,24(%a0)
	ori.l #349440,28(%a0)
	ori.w #26208,2(%a1)
	ori.w #1365,6(%a1)
	ori.w #68,10(%a1)
	ori.w #5,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,12(%a0)
	ori.w #21760,16(%a0)
	ori.w #26208,20(%a0)
	ori.w #1365,24(%a0)
	ori.l #4472832,28(%a0)
	ori.l #349440,(%a1)
	ori.w #26208,6(%a1)
	ori.w #1365,10(%a1)
	ori.w #68,14(%a1)
	ori.w #5,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,16(%a0)
	ori.w #21760,20(%a0)
	ori.w #26208,24(%a0)
	ori.w #1365,28(%a0)
	ori.l #4472832,(%a1)
	ori.l #349440,4(%a1)
	ori.w #26208,10(%a1)
	ori.w #1365,14(%a1)
	ori.w #68,18(%a1)
	ori.w #5,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,20(%a0)
	ori.w #21760,24(%a0)
	ori.w #26208,28(%a0)
	ori.w #1365,(%a1)
	ori.l #4472832,4(%a1)
	ori.l #349440,8(%a1)
	ori.w #26208,14(%a1)
	ori.w #1365,18(%a1)
	ori.w #68,22(%a1)
	ori.w #5,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,24(%a0)
	ori.w #21760,28(%a0)
	ori.w #26208,(%a1)
	ori.w #1365,4(%a1)
	ori.l #4472832,8(%a1)
	ori.l #349440,12(%a1)
	ori.w #26208,18(%a1)
	ori.w #1365,22(%a1)
	ori.w #68,26(%a1)
	ori.w #5,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
goldsf1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #16384,28(%a0)
	ori.w #21760,(%a1)
	ori.w #26208,4(%a1)
	ori.w #1365,8(%a1)
	ori.l #4472832,12(%a1)
	ori.l #349440,16(%a1)
	ori.w #26208,22(%a1)
	ori.w #1365,26(%a1)
	ori.w #68,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf0_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #51,2(%a1)
	ori.w #800,6(%a1)
	ori.w #8960,10(%a1)
	ori.l #208896,12(%a1)
	ori.w #51,16(%a1)
	ori.w #800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #51,16(%a1)
	ori.w #800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.w #51,28(%a0)
	ori.w #12288,(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #13056,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #51,(%a1)
	ori.w #800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #51,30(%a0)
	ori.l #208896,(%a1)
	ori.w #50,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #13056,2(%a1)
	ori.l #204800,4(%a1)
	ori.l #143360,8(%a1)
	ori.w #51,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.l #143360,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #51,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.l #208896,(%a1)
	ori.l #204800,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #51,(%a1)
	ori.w #50,4(%a1)
	ori.w #560,8(%a1)
	ori.w #816,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #816,(%a1)
	ori.w #800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #13056,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #12800,20(%a0)
	ori.w #8960,24(%a0)
	ori.w #13056,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #816,16(%a0)
	ori.w #800,20(%a0)
	ori.w #560,24(%a0)
	ori.w #816,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #8960,8(%a0)
	ori.w #816,12(%a0)
	ori.w #816,16(%a0)
	ori.w #50,20(%a0)
	ori.w #35,24(%a0)
	ori.w #51,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.l #204800,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #816,12(%a0)
	ori.w #51,16(%a0)
	ori.w #50,20(%a0)
	ori.l #143360,24(%a0)
	ori.l #208896,28(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #3,22(%a0)
	ori.w #12288,16(%a1)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,8(%a1)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.w #51,16(%a0)
	ori.l #204800,20(%a0)
	ori.w #8960,26(%a0)
	ori.w #13056,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #51,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #208896,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,24(%a1)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #3,6(%a0)
	ori.w #12288,(%a1)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #560,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #8960,26(%a0)
	ori.w #816,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #2,26(%a0)
	ori.w #8192,20(%a1)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #2,10(%a0)
	ori.w #8192,4(%a1)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #12800,22(%a0)
	ori.w #560,26(%a0)
	ori.w #51,30(%a0)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,12(%a1)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #51,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.w #8960,26(%a1)
	ori.w #816,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,(%a0)
	ori.w #800,4(%a0)
	ori.w #35,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13056,18(%a0)
	ori.w #800,22(%a0)
	ori.w #35,26(%a0)
	ori.w #3,30(%a0)
	ori.w #12288,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,(%a0)
	ori.w #50,4(%a0)
	ori.l #143360,8(%a0)
	ori.w #13056,14(%a0)
	ori.w #816,18(%a0)
	ori.w #50,22(%a0)
	ori.w #2,26(%a0)
	ori.w #12288,24(%a1)
	ori.w #13056,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,(%a0)
	ori.l #204800,4(%a0)
	ori.w #8960,10(%a0)
	ori.w #816,14(%a0)
	ori.w #51,18(%a0)
	ori.w #3,22(%a0)
	ori.w #8192,20(%a1)
	ori.w #8960,24(%a1)
	ori.w #816,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #208896,(%a0)
	ori.w #12800,6(%a0)
	ori.w #560,10(%a0)
	ori.w #51,14(%a0)
	ori.w #3,18(%a0)
	ori.w #12288,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #560,24(%a1)
	ori.w #51,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,2(%a0)
	ori.w #800,6(%a0)
	ori.w #35,10(%a0)
	ori.w #3,14(%a0)
	ori.w #12288,12(%a1)
	ori.w #13056,16(%a1)
	ori.w #800,20(%a1)
	ori.w #35,24(%a1)
	ori.l #208896,28(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #816,2(%a0)
	ori.w #50,6(%a0)
	ori.w #2,10(%a0)
	ori.w #12288,8(%a1)
	ori.w #13056,12(%a1)
	ori.w #816,16(%a1)
	ori.w #50,20(%a1)
	ori.l #143360,24(%a1)
	ori.w #13056,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #51,2(%a0)
	ori.w #3,6(%a0)
	ori.w #8192,4(%a1)
	ori.w #8960,8(%a1)
	ori.w #816,12(%a1)
	ori.w #51,16(%a1)
	ori.l #204800,20(%a1)
	ori.w #8960,26(%a1)
	ori.w #816,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf0_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #2,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #12288,(%a1)
	ori.w #12800,4(%a1)
	ori.w #560,8(%a1)
	ori.w #51,12(%a1)
	ori.l #208896,16(%a1)
	ori.w #12800,22(%a1)
	ori.w #560,26(%a1)
	ori.w #51,30(%a1)
	lea 128(%a2),%a2
	jmp (%a4)
cablesf1_0_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,2(%a0)
	ori.w #35,6(%a0)
	ori.w #816,10(%a0)
	ori.w #12800,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #35,20(%a0)
	ori.w #816,24(%a0)
	ori.w #12800,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.w #12800,18(%a0)
	ori.l #208896,20(%a0)
	ori.w #35,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12800,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #35,14(%a0)
	ori.w #816,18(%a0)
	ori.w #12800,22(%a0)
	ori.l #208896,24(%a0)
	ori.w #35,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #35,18(%a0)
	ori.w #816,22(%a0)
	ori.w #12800,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #35,(%a1)
	ori.w #816,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #35,22(%a0)
	ori.w #816,26(%a0)
	ori.w #12800,30(%a0)
	ori.l #208896,(%a1)
	ori.w #35,4(%a1)
	ori.w #816,8(%a1)
	ori.w #12800,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.w #12800,2(%a1)
	ori.l #208896,4(%a1)
	ori.w #35,8(%a1)
	ori.w #816,12(%a1)
	ori.w #12800,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #35,30(%a0)
	ori.w #816,2(%a1)
	ori.w #12800,6(%a1)
	ori.l #208896,8(%a1)
	ori.w #35,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_0_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #35,2(%a1)
	ori.w #816,6(%a1)
	ori.w #12800,10(%a1)
	ori.l #208896,12(%a1)
	ori.w #35,16(%a1)
	ori.w #816,20(%a1)
	ori.w #12800,24(%a1)
	ori.w #12288,28(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #35,6(%a0)
	ori.w #816,10(%a0)
	ori.l #209408,12(%a0)
	ori.l #2306048,16(%a0)
	ori.w #816,20(%a0)
	ori.w #12800,24(%a0)
	ori.w #12288,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,6(%a0)
	ori.w #35,10(%a0)
	ori.w #816,14(%a0)
	ori.l #209408,16(%a0)
	ori.l #2306048,20(%a0)
	ori.w #816,24(%a0)
	ori.w #12800,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #35,14(%a0)
	ori.w #816,18(%a0)
	ori.l #209408,20(%a0)
	ori.l #2306048,24(%a0)
	ori.w #816,28(%a0)
	ori.w #12800,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #35,18(%a0)
	ori.w #816,22(%a0)
	ori.l #209408,24(%a0)
	ori.l #2306048,28(%a0)
	ori.w #816,(%a1)
	ori.w #12800,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #35,22(%a0)
	ori.w #816,26(%a0)
	ori.l #209408,28(%a0)
	ori.l #2306048,(%a1)
	ori.w #816,4(%a1)
	ori.w #12800,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #35,26(%a0)
	ori.w #816,30(%a0)
	ori.l #209408,(%a1)
	ori.l #2306048,4(%a1)
	ori.w #816,8(%a1)
	ori.w #12800,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #35,30(%a0)
	ori.w #816,2(%a1)
	ori.l #209408,4(%a1)
	ori.l #2306048,8(%a1)
	ori.w #816,12(%a1)
	ori.w #12800,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_1_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #35,2(%a1)
	ori.w #816,6(%a1)
	ori.l #209408,8(%a1)
	ori.l #2306048,12(%a1)
	ori.w #816,16(%a1)
	ori.w #12800,20(%a1)
	ori.w #12288,24(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #3,2(%a0)
	ori.w #803,6(%a0)
	ori.w #12848,10(%a0)
	ori.l #208896,12(%a0)
	ori.w #803,16(%a0)
	ori.w #12848,20(%a0)
	ori.w #12288,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #3,6(%a0)
	ori.w #803,10(%a0)
	ori.w #12848,14(%a0)
	ori.l #208896,16(%a0)
	ori.w #803,20(%a0)
	ori.w #12848,24(%a0)
	ori.w #12288,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,10(%a0)
	ori.w #803,14(%a0)
	ori.w #12848,18(%a0)
	ori.l #208896,20(%a0)
	ori.w #803,24(%a0)
	ori.w #12848,28(%a0)
	ori.w #12288,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,14(%a0)
	ori.w #803,18(%a0)
	ori.w #12848,22(%a0)
	ori.l #208896,24(%a0)
	ori.w #803,28(%a0)
	ori.w #12848,(%a1)
	ori.w #12288,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,18(%a0)
	ori.w #803,22(%a0)
	ori.w #12848,26(%a0)
	ori.l #208896,28(%a0)
	ori.w #803,(%a1)
	ori.w #12848,4(%a1)
	ori.w #12288,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,22(%a0)
	ori.w #803,26(%a0)
	ori.w #12848,30(%a0)
	ori.l #208896,(%a1)
	ori.w #803,4(%a1)
	ori.w #12848,8(%a1)
	ori.w #12288,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,26(%a0)
	ori.w #803,30(%a0)
	ori.w #12848,2(%a1)
	ori.l #208896,4(%a1)
	ori.w #803,8(%a1)
	ori.w #12848,12(%a1)
	ori.w #12288,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_2_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #3,30(%a0)
	ori.w #803,2(%a1)
	ori.w #12848,6(%a1)
	ori.l #208896,8(%a1)
	ori.w #803,12(%a1)
	ori.w #12848,16(%a1)
	ori.w #12288,20(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #819,6(%a0)
	ori.l #209408,8(%a0)
	ori.l #2306048,12(%a0)
	ori.w #13104,16(%a0)
	ori.w #12800,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #819,10(%a0)
	ori.l #209408,12(%a0)
	ori.l #2306048,16(%a0)
	ori.w #13104,20(%a0)
	ori.w #12800,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #819,14(%a0)
	ori.l #209408,16(%a0)
	ori.l #2306048,20(%a0)
	ori.w #13104,24(%a0)
	ori.w #12800,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,14(%a0)
	ori.w #819,18(%a0)
	ori.l #209408,20(%a0)
	ori.l #2306048,24(%a0)
	ori.w #13104,28(%a0)
	ori.w #12800,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #819,22(%a0)
	ori.l #209408,24(%a0)
	ori.l #2306048,28(%a0)
	ori.w #13104,(%a1)
	ori.w #12800,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #819,26(%a0)
	ori.l #209408,28(%a0)
	ori.l #2306048,(%a1)
	ori.w #13104,4(%a1)
	ori.w #12800,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #819,30(%a0)
	ori.l #209408,(%a1)
	ori.l #2306048,4(%a1)
	ori.w #13104,8(%a1)
	ori.w #12800,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_3_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #819,2(%a1)
	ori.l #209408,4(%a1)
	ori.l #2306048,8(%a1)
	ori.w #13104,12(%a1)
	ori.w #12800,16(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,2(%a0)
	ori.w #13107,6(%a0)
	ori.l #2306560,8(%a0)
	ori.w #13107,12(%a0)
	ori.w #12800,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,6(%a0)
	ori.w #13107,10(%a0)
	ori.l #2306560,12(%a0)
	ori.w #13107,16(%a0)
	ori.w #12800,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,10(%a0)
	ori.w #13107,14(%a0)
	ori.l #2306560,16(%a0)
	ori.w #13107,20(%a0)
	ori.w #12800,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #35,14(%a0)
	ori.w #13107,18(%a0)
	ori.l #2306560,20(%a0)
	ori.w #13107,24(%a0)
	ori.w #12800,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,18(%a0)
	ori.w #13107,22(%a0)
	ori.l #2306560,24(%a0)
	ori.w #13107,28(%a0)
	ori.w #12800,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,22(%a0)
	ori.w #13107,26(%a0)
	ori.l #2306560,28(%a0)
	ori.w #13107,(%a1)
	ori.w #12800,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,26(%a0)
	ori.w #13107,30(%a0)
	ori.l #2306560,(%a1)
	ori.w #13107,4(%a1)
	ori.w #12800,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_4_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #35,30(%a0)
	ori.w #13107,2(%a1)
	ori.l #2306560,4(%a1)
	ori.w #13107,8(%a1)
	ori.w #12800,12(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #803,2(%a0)
	ori.l #209459,4(%a0)
	ori.l #857944064,8(%a0)
	ori.w #12848,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #803,6(%a0)
	ori.l #209459,8(%a0)
	ori.l #857944064,12(%a0)
	ori.w #12848,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #803,10(%a0)
	ori.l #209459,12(%a0)
	ori.l #857944064,16(%a0)
	ori.w #12848,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #803,14(%a0)
	ori.l #209459,16(%a0)
	ori.l #857944064,20(%a0)
	ori.w #12848,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #803,18(%a0)
	ori.l #209459,20(%a0)
	ori.l #857944064,24(%a0)
	ori.w #12848,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #803,22(%a0)
	ori.l #209459,24(%a0)
	ori.l #857944064,28(%a0)
	ori.w #12848,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #803,26(%a0)
	ori.l #209459,28(%a0)
	ori.l #857944064,(%a1)
	ori.w #12848,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_5_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #803,30(%a0)
	ori.l #209459,(%a1)
	ori.l #857944064,4(%a1)
	ori.w #12848,8(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,2(%a0)
	ori.l #857944627,4(%a0)
	ori.w #12851,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,6(%a0)
	ori.l #857944627,8(%a0)
	ori.w #12851,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,10(%a0)
	ori.l #857944627,12(%a0)
	ori.w #12851,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,14(%a0)
	ori.l #857944627,16(%a0)
	ori.w #12851,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,18(%a0)
	ori.l #857944627,20(%a0)
	ori.w #12851,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,22(%a0)
	ori.l #857944627,24(%a0)
	ori.w #12851,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13091,26(%a0)
	ori.l #857944627,28(%a0)
	ori.w #12851,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_6_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13091,30(%a0)
	ori.l #857944627,(%a1)
	ori.w #12851,4(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_7_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_8_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,(%a0)
	ori.l #842215987,4(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,4(%a0)
	ori.l #842215987,8(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,8(%a0)
	ori.l #842215987,12(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,12(%a0)
	ori.l #842215987,16(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,16(%a0)
	ori.l #842215987,20(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,20(%a0)
	ori.l #842215987,24(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.l #857944867,24(%a0)
	ori.l #842215987,28(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_9_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.l #857944867,28(%a0)
	ori.l #842215987,(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,(%a0)
	ori.l #842216227,4(%a0)
	ori.w #12851,10(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,4(%a0)
	ori.l #842216227,8(%a0)
	ori.w #12851,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,8(%a0)
	ori.l #842216227,12(%a0)
	ori.w #12851,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,12(%a0)
	ori.l #842216227,16(%a0)
	ori.w #12851,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,16(%a0)
	ori.l #842216227,20(%a0)
	ori.w #12851,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13091,20(%a0)
	ori.l #842216227,24(%a0)
	ori.w #12851,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13091,24(%a0)
	ori.l #842216227,28(%a0)
	ori.w #12851,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_10_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13091,28(%a0)
	ori.l #842216227,(%a1)
	ori.w #12851,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13088,(%a0)
	ori.l #842215424,4(%a0)
	ori.l #209699,8(%a0)
	ori.w #563,14(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13088,4(%a0)
	ori.l #842215424,8(%a0)
	ori.l #209699,12(%a0)
	ori.w #563,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13088,8(%a0)
	ori.l #842215424,12(%a0)
	ori.l #209699,16(%a0)
	ori.w #563,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13088,12(%a0)
	ori.l #842215424,16(%a0)
	ori.l #209699,20(%a0)
	ori.w #563,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13088,16(%a0)
	ori.l #842215424,20(%a0)
	ori.l #209699,24(%a0)
	ori.w #563,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13088,20(%a0)
	ori.l #842215424,24(%a0)
	ori.l #209699,28(%a0)
	ori.w #563,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13088,24(%a0)
	ori.l #842215424,28(%a0)
	ori.l #209699,(%a1)
	ori.w #563,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_11_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13088,28(%a0)
	ori.l #842215424,(%a1)
	ori.l #209699,4(%a1)
	ori.w #563,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12835,4(%a0)
	ori.l #3355392,8(%a0)
	ori.w #12835,14(%a0)
	ori.w #51,18(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,4(%a0)
	ori.w #12835,8(%a0)
	ori.l #3355392,12(%a0)
	ori.w #12835,18(%a0)
	ori.w #51,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,8(%a0)
	ori.w #12835,12(%a0)
	ori.l #3355392,16(%a0)
	ori.w #12835,22(%a0)
	ori.w #51,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,12(%a0)
	ori.w #12835,16(%a0)
	ori.l #3355392,20(%a0)
	ori.w #12835,26(%a0)
	ori.w #51,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,16(%a0)
	ori.w #12835,20(%a0)
	ori.l #3355392,24(%a0)
	ori.w #12835,30(%a0)
	ori.w #51,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,20(%a0)
	ori.w #12835,24(%a0)
	ori.l #3355392,28(%a0)
	ori.w #12835,2(%a1)
	ori.w #51,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,24(%a0)
	ori.w #12835,28(%a0)
	ori.l #3355392,(%a1)
	ori.w #12835,6(%a1)
	ori.w #51,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_12_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,28(%a0)
	ori.w #12835,(%a1)
	ori.l #3355392,4(%a1)
	ori.w #12835,10(%a1)
	ori.w #51,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,(%a0)
	ori.w #12832,4(%a0)
	ori.l #3354624,8(%a0)
	ori.l #209664,12(%a0)
	ori.w #547,18(%a0)
	ori.w #51,22(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,4(%a0)
	ori.w #12832,8(%a0)
	ori.l #3354624,12(%a0)
	ori.l #209664,16(%a0)
	ori.w #547,22(%a0)
	ori.w #51,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #13056,8(%a0)
	ori.w #12832,12(%a0)
	ori.l #3354624,16(%a0)
	ori.l #209664,20(%a0)
	ori.w #547,26(%a0)
	ori.w #51,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,12(%a0)
	ori.w #12832,16(%a0)
	ori.l #3354624,20(%a0)
	ori.l #209664,24(%a0)
	ori.w #547,30(%a0)
	ori.w #51,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,16(%a0)
	ori.w #12832,20(%a0)
	ori.l #3354624,24(%a0)
	ori.l #209664,28(%a0)
	ori.w #547,2(%a1)
	ori.w #51,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,20(%a0)
	ori.w #12832,24(%a0)
	ori.l #3354624,28(%a0)
	ori.l #209664,(%a1)
	ori.w #547,6(%a1)
	ori.w #51,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,24(%a0)
	ori.w #12832,28(%a0)
	ori.l #3354624,(%a1)
	ori.l #209664,4(%a1)
	ori.w #547,10(%a1)
	ori.w #51,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_13_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #13056,28(%a0)
	ori.w #12832,(%a1)
	ori.l #3354624,4(%a1)
	ori.l #209664,8(%a1)
	ori.w #547,14(%a1)
	ori.w #51,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #12288,(%a0)
	ori.w #13088,4(%a0)
	ori.w #563,8(%a0)
	ori.l #208896,12(%a0)
	ori.w #13088,18(%a0)
	ori.w #563,22(%a0)
	ori.w #3,26(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #12288,4(%a0)
	ori.w #13088,8(%a0)
	ori.w #563,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #13088,22(%a0)
	ori.w #563,26(%a0)
	ori.w #3,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13088,12(%a0)
	ori.w #563,16(%a0)
	ori.l #208896,20(%a0)
	ori.w #13088,26(%a0)
	ori.w #563,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13088,16(%a0)
	ori.w #563,20(%a0)
	ori.l #208896,24(%a0)
	ori.w #13088,30(%a0)
	ori.w #563,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13088,20(%a0)
	ori.w #563,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #13088,2(%a1)
	ori.w #563,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13088,24(%a0)
	ori.w #563,28(%a0)
	ori.l #208896,(%a1)
	ori.w #13088,6(%a1)
	ori.w #563,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13088,28(%a0)
	ori.w #563,(%a1)
	ori.l #208896,4(%a1)
	ori.w #13088,10(%a1)
	ori.w #563,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_14_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13088,(%a1)
	ori.w #563,4(%a1)
	ori.l #208896,8(%a1)
	ori.w #13088,14(%a1)
	ori.w #563,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	ori.w #12288,(%a0)
	ori.w #13056,4(%a0)
	ori.w #544,8(%a0)
	ori.l #3354624,12(%a0)
	ori.l #209664,16(%a0)
	ori.w #544,22(%a0)
	ori.w #51,26(%a0)
	ori.w #3,30(%a0)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,4(%a0)
	ori.w #13056,8(%a0)
	ori.w #544,12(%a0)
	ori.l #3354624,16(%a0)
	ori.l #209664,20(%a0)
	ori.w #544,26(%a0)
	ori.w #51,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #544,16(%a0)
	ori.l #3354624,20(%a0)
	ori.l #209664,24(%a0)
	ori.w #544,30(%a0)
	ori.w #51,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #544,20(%a0)
	ori.l #3354624,24(%a0)
	ori.l #209664,28(%a0)
	ori.w #544,2(%a1)
	ori.w #51,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13056,20(%a0)
	ori.w #544,24(%a0)
	ori.l #3354624,28(%a0)
	ori.l #209664,(%a1)
	ori.w #544,6(%a1)
	ori.w #51,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13056,24(%a0)
	ori.w #544,28(%a0)
	ori.l #3354624,(%a1)
	ori.l #209664,4(%a1)
	ori.w #544,10(%a1)
	ori.w #51,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #544,(%a1)
	ori.l #3354624,4(%a1)
	ori.l #209664,8(%a1)
	ori.w #544,14(%a1)
	ori.w #51,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_15_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13056,(%a1)
	ori.w #544,4(%a1)
	ori.l #3354624,8(%a1)
	ori.l #209664,12(%a1)
	ori.w #544,18(%a1)
	ori.w #51,22(%a1)
	ori.w #3,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_0:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,(%a0)
	ori.w #13056,4(%a0)
	ori.w #544,8(%a0)
	ori.w #51,12(%a0)
	ori.l #208896,16(%a0)
	ori.w #13056,22(%a0)
	ori.w #544,26(%a0)
	ori.w #51,30(%a0)
	ori.w #3,2(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_1:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,4(%a0)
	ori.w #13056,8(%a0)
	ori.w #544,12(%a0)
	ori.w #51,16(%a0)
	ori.l #208896,20(%a0)
	ori.w #13056,26(%a0)
	ori.w #544,30(%a0)
	ori.w #51,2(%a1)
	ori.w #3,6(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_2:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,8(%a0)
	ori.w #13056,12(%a0)
	ori.w #544,16(%a0)
	ori.w #51,20(%a0)
	ori.l #208896,24(%a0)
	ori.w #13056,30(%a0)
	ori.w #544,2(%a1)
	ori.w #51,6(%a1)
	ori.w #3,10(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_3:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,12(%a0)
	ori.w #13056,16(%a0)
	ori.w #544,20(%a0)
	ori.w #51,24(%a0)
	ori.l #208896,28(%a0)
	ori.w #13056,2(%a1)
	ori.w #544,6(%a1)
	ori.w #51,10(%a1)
	ori.w #3,14(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_4:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,16(%a0)
	ori.w #13056,20(%a0)
	ori.w #544,24(%a0)
	ori.w #51,28(%a0)
	ori.l #208896,(%a1)
	ori.w #13056,6(%a1)
	ori.w #544,10(%a1)
	ori.w #51,14(%a1)
	ori.w #3,18(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_5:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,20(%a0)
	ori.w #13056,24(%a0)
	ori.w #544,28(%a0)
	ori.w #51,(%a1)
	ori.l #208896,4(%a1)
	ori.w #13056,10(%a1)
	ori.w #544,14(%a1)
	ori.w #51,18(%a1)
	ori.w #3,22(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_6:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,24(%a0)
	ori.w #13056,28(%a0)
	ori.w #544,(%a1)
	ori.w #51,4(%a1)
	ori.l #208896,8(%a1)
	ori.w #13056,14(%a1)
	ori.w #544,18(%a1)
	ori.w #51,22(%a1)
	ori.w #3,26(%a1)
	addq.l #2,%a2
	jmp (%a4)
cablesf1_16_7:
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a0
	sf 4832(%a0)
	add.w #128,%d2
	move.w (%a2,%d2.w),%d4
	bne.s 1f
	jsr take
1:	lea (%a3,%d4.w),%a1
	sf 4832(%a1)
	ori.w #12288,28(%a0)
	ori.w #13056,(%a1)
	ori.w #544,4(%a1)
	ori.w #51,8(%a1)
	ori.l #208896,12(%a1)
	ori.w #13056,18(%a1)
	ori.w #544,22(%a1)
	ori.w #51,26(%a1)
	ori.w #3,30(%a1)
	addq.l #2,%a2
	jmp (%a4)
	.section .bss
	.globl slots
	.balign 32
	.space 32
slots: .space 9664
	.text
	.balign 2
parts_of: .word 0,32767,16384,10923,8192,6554,5461,4681,4096,3641,3277,2979,2731,2521,2341,2185,2048,1928,1820,1725,1638,1560,1489,1425,1365,1311,1260,1214,1170,1130,1092,1057,1024,993,964,936,910,886,862,840,819,799,780,762,745,728,712,697,683,669,655,643,630,618,607,596,585,575,565,555,546,537,529,520,512,504,496,489,482,475,468,462,455,449,443,437,431,426,420,415,410,405,400,395,390,386,381,377,372,368,364,360,356,352,349,345,341,338,334,331,328,324,321,318,315,312,309,306,303,301,298,295,293,290,287,285,282,280,278,275,273,271,269,266,264,262,260,258,256,254,252,250,248,246,245,243,241,239,237,236,234,232,231,229,228,226,224,223,221,220,218,217,216,214,213,211,210,209,207,206,205,204,202,201,200,199,197,196,195,194,193,192,191,189,188,187,186,185,184,183,182,181,180,179,178,177,176,175,174,173,172,172,171,170,169,168,167,166,165,165,164,163,162,161,161,160,159,158,158,157,156,155,155,154,153,152,152,151,150,150,149,148,148,147,146,146,145,144,144,143,142,142,141,141,140,139,139,138,138,137,137,136,135,135,134,134,133,133,132,132,131,131,130,130,129,129,128,128,127,127,126,126,125,125,124,124,123,123,122,122,121,121,120,120,120,119,119,118,118,117,117,117,116,116,115,115,115,114,114,113,113,113,112,112,111,111,111,110,110,110,109,109,109,108,108,107,107,107,106,106,106,105,105,105,104,104,104,103,103,103,102,102,102,101,101,101,101,100,100,100,99,99,99,98,98,98,98,97,97,97,96,96,96,96,95,95,95,94,94,94,94,93,93,93,93,92,92,92,92,91,91,91,91,90,90,90,90,89,89,89,89,88,88,88,88,87,87,87,87,86,86,86,86,86,85,85,85,85,84,84,84,84,84,83,83,83,83,83,82,82,82,82,82,81,81,81,81,81,80,80,80,80,80,79,79,79,79,79,78,78,78,78,78,77,77,77,77,77,77,76,76,76,76,76,76,75,75,75,75,75,74,74,74,74,74,74,73,73,73,73,73,73,72,72,72,72,72,72,72,71,71,71,71,71,71,70,70,70,70,70,70,70,69,69,69,69,69,69,69,68,68,68,68,68,68,68,67,67,67,67,67,67,67,66,66,66,66,66,66,66,66,65,65,65,65,65,65,65,65,64,64,64
	.balign 4
tables = .+256
	.long steelst0_0_0,steelst0_0_1,steelst0_0_2,steelst0_0_3,steelst0_0_4,steelst0_0_5,steelst0_0_6,steelst0_0_7
	.long steelst0_1_0,steelst0_1_1,steelst0_1_2,steelst0_1_3,steelst0_1_4,steelst0_1_5,steelst0_1_6,steelst0_1_7
	.long steelst0_2_0,steelst0_2_1,steelst0_2_2,steelst0_2_3,steelst0_2_4,steelst0_2_5,steelst0_2_6,steelst0_2_7
	.long steelst0_3_0,steelst0_3_1,steelst0_3_2,steelst0_3_3,steelst0_3_4,steelst0_3_5,steelst0_3_6,steelst0_3_7
	.long steelst0_4_0,steelst0_4_1,steelst0_4_2,steelst0_4_3,steelst0_4_4,steelst0_4_5,steelst0_4_6,steelst0_4_7
	.long steelst0_5_0,steelst0_5_1,steelst0_5_2,steelst0_5_3,steelst0_5_4,steelst0_5_5,steelst0_5_6,steelst0_5_7
	.long steelst0_6_0,steelst0_6_1,steelst0_6_2,steelst0_6_3,steelst0_6_4,steelst0_6_5,steelst0_6_6,steelst0_6_7
	.long steelst0_7_0,steelst0_7_1,steelst0_7_2,steelst0_7_3,steelst0_7_4,steelst0_7_5,steelst0_7_6,steelst0_7_7
	.long steelst0_8_0,steelst0_8_1,steelst0_8_2,steelst0_8_3,steelst0_8_4,steelst0_8_5,steelst0_8_6,steelst0_8_7
	.long steelst0_9_0,steelst0_9_1,steelst0_9_2,steelst0_9_3,steelst0_9_4,steelst0_9_5,steelst0_9_6,steelst0_9_7
	.long steelst0_10_0,steelst0_10_1,steelst0_10_2,steelst0_10_3,steelst0_10_4,steelst0_10_5,steelst0_10_6,steelst0_10_7
	.long steelst0_11_0,steelst0_11_1,steelst0_11_2,steelst0_11_3,steelst0_11_4,steelst0_11_5,steelst0_11_6,steelst0_11_7
	.long steelst0_12_0,steelst0_12_1,steelst0_12_2,steelst0_12_3,steelst0_12_4,steelst0_12_5,steelst0_12_6,steelst0_12_7
	.long steelst0_13_0,steelst0_13_1,steelst0_13_2,steelst0_13_3,steelst0_13_4,steelst0_13_5,steelst0_13_6,steelst0_13_7
	.long steelst0_14_0,steelst0_14_1,steelst0_14_2,steelst0_14_3,steelst0_14_4,steelst0_14_5,steelst0_14_6,steelst0_14_7
	.long steelst0_15_0,steelst0_15_1,steelst0_15_2,steelst0_15_3,steelst0_15_4,steelst0_15_5,steelst0_15_6,steelst0_15_7
	.long steelst0_16_0,steelst0_16_1,steelst0_16_2,steelst0_16_3,steelst0_16_4,steelst0_16_5,steelst0_16_6,steelst0_16_7
	.long steelst1_0_0,steelst1_0_1,steelst1_0_2,steelst1_0_3,steelst1_0_4,steelst1_0_5,steelst1_0_6,steelst1_0_7
	.long steelst1_1_0,steelst1_1_1,steelst1_1_2,steelst1_1_3,steelst1_1_4,steelst1_1_5,steelst1_1_6,steelst1_1_7
	.long steelst1_2_0,steelst1_2_1,steelst1_2_2,steelst1_2_3,steelst1_2_4,steelst1_2_5,steelst1_2_6,steelst1_2_7
	.long steelst1_3_0,steelst1_3_1,steelst1_3_2,steelst1_3_3,steelst1_3_4,steelst1_3_5,steelst1_3_6,steelst1_3_7
	.long steelst1_4_0,steelst1_4_1,steelst1_4_2,steelst1_4_3,steelst1_4_4,steelst1_4_5,steelst1_4_6,steelst1_4_7
	.long steelst1_5_0,steelst1_5_1,steelst1_5_2,steelst1_5_3,steelst1_5_4,steelst1_5_5,steelst1_5_6,steelst1_5_7
	.long steelst1_6_0,steelst1_6_1,steelst1_6_2,steelst1_6_3,steelst1_6_4,steelst1_6_5,steelst1_6_6,steelst1_6_7
	.long steelst1_7_0,steelst1_7_1,steelst1_7_2,steelst1_7_3,steelst1_7_4,steelst1_7_5,steelst1_7_6,steelst1_7_7
	.long steelst1_8_0,steelst1_8_1,steelst1_8_2,steelst1_8_3,steelst1_8_4,steelst1_8_5,steelst1_8_6,steelst1_8_7
	.long steelst1_9_0,steelst1_9_1,steelst1_9_2,steelst1_9_3,steelst1_9_4,steelst1_9_5,steelst1_9_6,steelst1_9_7
	.long steelst1_10_0,steelst1_10_1,steelst1_10_2,steelst1_10_3,steelst1_10_4,steelst1_10_5,steelst1_10_6,steelst1_10_7
	.long steelst1_11_0,steelst1_11_1,steelst1_11_2,steelst1_11_3,steelst1_11_4,steelst1_11_5,steelst1_11_6,steelst1_11_7
	.long steelst1_12_0,steelst1_12_1,steelst1_12_2,steelst1_12_3,steelst1_12_4,steelst1_12_5,steelst1_12_6,steelst1_12_7
	.long steelst1_13_0,steelst1_13_1,steelst1_13_2,steelst1_13_3,steelst1_13_4,steelst1_13_5,steelst1_13_6,steelst1_13_7
	.long steelst1_14_0,steelst1_14_1,steelst1_14_2,steelst1_14_3,steelst1_14_4,steelst1_14_5,steelst1_14_6,steelst1_14_7
	.long steelst1_15_0,steelst1_15_1,steelst1_15_2,steelst1_15_3,steelst1_15_4,steelst1_15_5,steelst1_15_6,steelst1_15_7
	.long steelst1_16_0,steelst1_16_1,steelst1_16_2,steelst1_16_3,steelst1_16_4,steelst1_16_5,steelst1_16_6,steelst1_16_7
	.long thickst0_0_0,thickst0_0_1,thickst0_0_2,thickst0_0_3,thickst0_0_4,thickst0_0_5,thickst0_0_6,thickst0_0_7
	.long thickst0_1_0,thickst0_1_1,thickst0_1_2,thickst0_1_3,thickst0_1_4,thickst0_1_5,thickst0_1_6,thickst0_1_7
	.long thickst0_2_0,thickst0_2_1,thickst0_2_2,thickst0_2_3,thickst0_2_4,thickst0_2_5,thickst0_2_6,thickst0_2_7
	.long thickst0_3_0,thickst0_3_1,thickst0_3_2,thickst0_3_3,thickst0_3_4,thickst0_3_5,thickst0_3_6,thickst0_3_7
	.long thickst0_4_0,thickst0_4_1,thickst0_4_2,thickst0_4_3,thickst0_4_4,thickst0_4_5,thickst0_4_6,thickst0_4_7
	.long thickst0_5_0,thickst0_5_1,thickst0_5_2,thickst0_5_3,thickst0_5_4,thickst0_5_5,thickst0_5_6,thickst0_5_7
	.long thickst0_6_0,thickst0_6_1,thickst0_6_2,thickst0_6_3,thickst0_6_4,thickst0_6_5,thickst0_6_6,thickst0_6_7
	.long thickst0_7_0,thickst0_7_1,thickst0_7_2,thickst0_7_3,thickst0_7_4,thickst0_7_5,thickst0_7_6,thickst0_7_7
	.long thickst0_8_0,thickst0_8_1,thickst0_8_2,thickst0_8_3,thickst0_8_4,thickst0_8_5,thickst0_8_6,thickst0_8_7
	.long thickst0_9_0,thickst0_9_1,thickst0_9_2,thickst0_9_3,thickst0_9_4,thickst0_9_5,thickst0_9_6,thickst0_9_7
	.long thickst0_10_0,thickst0_10_1,thickst0_10_2,thickst0_10_3,thickst0_10_4,thickst0_10_5,thickst0_10_6,thickst0_10_7
	.long thickst0_11_0,thickst0_11_1,thickst0_11_2,thickst0_11_3,thickst0_11_4,thickst0_11_5,thickst0_11_6,thickst0_11_7
	.long thickst0_12_0,thickst0_12_1,thickst0_12_2,thickst0_12_3,thickst0_12_4,thickst0_12_5,thickst0_12_6,thickst0_12_7
	.long thickst0_13_0,thickst0_13_1,thickst0_13_2,thickst0_13_3,thickst0_13_4,thickst0_13_5,thickst0_13_6,thickst0_13_7
	.long thickst0_14_0,thickst0_14_1,thickst0_14_2,thickst0_14_3,thickst0_14_4,thickst0_14_5,thickst0_14_6,thickst0_14_7
	.long thickst0_15_0,thickst0_15_1,thickst0_15_2,thickst0_15_3,thickst0_15_4,thickst0_15_5,thickst0_15_6,thickst0_15_7
	.long thickst0_16_0,thickst0_16_1,thickst0_16_2,thickst0_16_3,thickst0_16_4,thickst0_16_5,thickst0_16_6,thickst0_16_7
	.long thickst1_0_0,thickst1_0_1,thickst1_0_2,thickst1_0_3,thickst1_0_4,thickst1_0_5,thickst1_0_6,thickst1_0_7
	.long thickst1_1_0,thickst1_1_1,thickst1_1_2,thickst1_1_3,thickst1_1_4,thickst1_1_5,thickst1_1_6,thickst1_1_7
	.long thickst1_2_0,thickst1_2_1,thickst1_2_2,thickst1_2_3,thickst1_2_4,thickst1_2_5,thickst1_2_6,thickst1_2_7
	.long thickst1_3_0,thickst1_3_1,thickst1_3_2,thickst1_3_3,thickst1_3_4,thickst1_3_5,thickst1_3_6,thickst1_3_7
	.long thickst1_4_0,thickst1_4_1,thickst1_4_2,thickst1_4_3,thickst1_4_4,thickst1_4_5,thickst1_4_6,thickst1_4_7
	.long thickst1_5_0,thickst1_5_1,thickst1_5_2,thickst1_5_3,thickst1_5_4,thickst1_5_5,thickst1_5_6,thickst1_5_7
	.long thickst1_6_0,thickst1_6_1,thickst1_6_2,thickst1_6_3,thickst1_6_4,thickst1_6_5,thickst1_6_6,thickst1_6_7
	.long thickst1_7_0,thickst1_7_1,thickst1_7_2,thickst1_7_3,thickst1_7_4,thickst1_7_5,thickst1_7_6,thickst1_7_7
	.long thickst1_8_0,thickst1_8_1,thickst1_8_2,thickst1_8_3,thickst1_8_4,thickst1_8_5,thickst1_8_6,thickst1_8_7
	.long thickst1_9_0,thickst1_9_1,thickst1_9_2,thickst1_9_3,thickst1_9_4,thickst1_9_5,thickst1_9_6,thickst1_9_7
	.long thickst1_10_0,thickst1_10_1,thickst1_10_2,thickst1_10_3,thickst1_10_4,thickst1_10_5,thickst1_10_6,thickst1_10_7
	.long thickst1_11_0,thickst1_11_1,thickst1_11_2,thickst1_11_3,thickst1_11_4,thickst1_11_5,thickst1_11_6,thickst1_11_7
	.long thickst1_12_0,thickst1_12_1,thickst1_12_2,thickst1_12_3,thickst1_12_4,thickst1_12_5,thickst1_12_6,thickst1_12_7
	.long thickst1_13_0,thickst1_13_1,thickst1_13_2,thickst1_13_3,thickst1_13_4,thickst1_13_5,thickst1_13_6,thickst1_13_7
	.long thickst1_14_0,thickst1_14_1,thickst1_14_2,thickst1_14_3,thickst1_14_4,thickst1_14_5,thickst1_14_6,thickst1_14_7
	.long thickst1_15_0,thickst1_15_1,thickst1_15_2,thickst1_15_3,thickst1_15_4,thickst1_15_5,thickst1_15_6,thickst1_15_7
	.long thickst1_16_0,thickst1_16_1,thickst1_16_2,thickst1_16_3,thickst1_16_4,thickst1_16_5,thickst1_16_6,thickst1_16_7
	.long goldst0_0_0,goldst0_0_1,goldst0_0_2,goldst0_0_3,goldst0_0_4,goldst0_0_5,goldst0_0_6,goldst0_0_7
	.long goldst0_1_0,goldst0_1_1,goldst0_1_2,goldst0_1_3,goldst0_1_4,goldst0_1_5,goldst0_1_6,goldst0_1_7
	.long goldst0_2_0,goldst0_2_1,goldst0_2_2,goldst0_2_3,goldst0_2_4,goldst0_2_5,goldst0_2_6,goldst0_2_7
	.long goldst0_3_0,goldst0_3_1,goldst0_3_2,goldst0_3_3,goldst0_3_4,goldst0_3_5,goldst0_3_6,goldst0_3_7
	.long goldst0_4_0,goldst0_4_1,goldst0_4_2,goldst0_4_3,goldst0_4_4,goldst0_4_5,goldst0_4_6,goldst0_4_7
	.long goldst0_5_0,goldst0_5_1,goldst0_5_2,goldst0_5_3,goldst0_5_4,goldst0_5_5,goldst0_5_6,goldst0_5_7
	.long goldst0_6_0,goldst0_6_1,goldst0_6_2,goldst0_6_3,goldst0_6_4,goldst0_6_5,goldst0_6_6,goldst0_6_7
	.long goldst0_7_0,goldst0_7_1,goldst0_7_2,goldst0_7_3,goldst0_7_4,goldst0_7_5,goldst0_7_6,goldst0_7_7
	.long goldst0_8_0,goldst0_8_1,goldst0_8_2,goldst0_8_3,goldst0_8_4,goldst0_8_5,goldst0_8_6,goldst0_8_7
	.long goldst0_9_0,goldst0_9_1,goldst0_9_2,goldst0_9_3,goldst0_9_4,goldst0_9_5,goldst0_9_6,goldst0_9_7
	.long goldst0_10_0,goldst0_10_1,goldst0_10_2,goldst0_10_3,goldst0_10_4,goldst0_10_5,goldst0_10_6,goldst0_10_7
	.long goldst0_11_0,goldst0_11_1,goldst0_11_2,goldst0_11_3,goldst0_11_4,goldst0_11_5,goldst0_11_6,goldst0_11_7
	.long goldst0_12_0,goldst0_12_1,goldst0_12_2,goldst0_12_3,goldst0_12_4,goldst0_12_5,goldst0_12_6,goldst0_12_7
	.long goldst0_13_0,goldst0_13_1,goldst0_13_2,goldst0_13_3,goldst0_13_4,goldst0_13_5,goldst0_13_6,goldst0_13_7
	.long goldst0_14_0,goldst0_14_1,goldst0_14_2,goldst0_14_3,goldst0_14_4,goldst0_14_5,goldst0_14_6,goldst0_14_7
	.long goldst0_15_0,goldst0_15_1,goldst0_15_2,goldst0_15_3,goldst0_15_4,goldst0_15_5,goldst0_15_6,goldst0_15_7
	.long goldst0_16_0,goldst0_16_1,goldst0_16_2,goldst0_16_3,goldst0_16_4,goldst0_16_5,goldst0_16_6,goldst0_16_7
	.long goldst1_0_0,goldst1_0_1,goldst1_0_2,goldst1_0_3,goldst1_0_4,goldst1_0_5,goldst1_0_6,goldst1_0_7
	.long goldst1_1_0,goldst1_1_1,goldst1_1_2,goldst1_1_3,goldst1_1_4,goldst1_1_5,goldst1_1_6,goldst1_1_7
	.long goldst1_2_0,goldst1_2_1,goldst1_2_2,goldst1_2_3,goldst1_2_4,goldst1_2_5,goldst1_2_6,goldst1_2_7
	.long goldst1_3_0,goldst1_3_1,goldst1_3_2,goldst1_3_3,goldst1_3_4,goldst1_3_5,goldst1_3_6,goldst1_3_7
	.long goldst1_4_0,goldst1_4_1,goldst1_4_2,goldst1_4_3,goldst1_4_4,goldst1_4_5,goldst1_4_6,goldst1_4_7
	.long goldst1_5_0,goldst1_5_1,goldst1_5_2,goldst1_5_3,goldst1_5_4,goldst1_5_5,goldst1_5_6,goldst1_5_7
	.long goldst1_6_0,goldst1_6_1,goldst1_6_2,goldst1_6_3,goldst1_6_4,goldst1_6_5,goldst1_6_6,goldst1_6_7
	.long goldst1_7_0,goldst1_7_1,goldst1_7_2,goldst1_7_3,goldst1_7_4,goldst1_7_5,goldst1_7_6,goldst1_7_7
	.long goldst1_8_0,goldst1_8_1,goldst1_8_2,goldst1_8_3,goldst1_8_4,goldst1_8_5,goldst1_8_6,goldst1_8_7
	.long goldst1_9_0,goldst1_9_1,goldst1_9_2,goldst1_9_3,goldst1_9_4,goldst1_9_5,goldst1_9_6,goldst1_9_7
	.long goldst1_10_0,goldst1_10_1,goldst1_10_2,goldst1_10_3,goldst1_10_4,goldst1_10_5,goldst1_10_6,goldst1_10_7
	.long goldst1_11_0,goldst1_11_1,goldst1_11_2,goldst1_11_3,goldst1_11_4,goldst1_11_5,goldst1_11_6,goldst1_11_7
	.long goldst1_12_0,goldst1_12_1,goldst1_12_2,goldst1_12_3,goldst1_12_4,goldst1_12_5,goldst1_12_6,goldst1_12_7
	.long goldst1_13_0,goldst1_13_1,goldst1_13_2,goldst1_13_3,goldst1_13_4,goldst1_13_5,goldst1_13_6,goldst1_13_7
	.long goldst1_14_0,goldst1_14_1,goldst1_14_2,goldst1_14_3,goldst1_14_4,goldst1_14_5,goldst1_14_6,goldst1_14_7
	.long goldst1_15_0,goldst1_15_1,goldst1_15_2,goldst1_15_3,goldst1_15_4,goldst1_15_5,goldst1_15_6,goldst1_15_7
	.long goldst1_16_0,goldst1_16_1,goldst1_16_2,goldst1_16_3,goldst1_16_4,goldst1_16_5,goldst1_16_6,goldst1_16_7
	.long cablest0_0_0,cablest0_0_1,cablest0_0_2,cablest0_0_3,cablest0_0_4,cablest0_0_5,cablest0_0_6,cablest0_0_7
	.long cablest0_1_0,cablest0_1_1,cablest0_1_2,cablest0_1_3,cablest0_1_4,cablest0_1_5,cablest0_1_6,cablest0_1_7
	.long cablest0_2_0,cablest0_2_1,cablest0_2_2,cablest0_2_3,cablest0_2_4,cablest0_2_5,cablest0_2_6,cablest0_2_7
	.long cablest0_3_0,cablest0_3_1,cablest0_3_2,cablest0_3_3,cablest0_3_4,cablest0_3_5,cablest0_3_6,cablest0_3_7
	.long cablest0_4_0,cablest0_4_1,cablest0_4_2,cablest0_4_3,cablest0_4_4,cablest0_4_5,cablest0_4_6,cablest0_4_7
	.long cablest0_5_0,cablest0_5_1,cablest0_5_2,cablest0_5_3,cablest0_5_4,cablest0_5_5,cablest0_5_6,cablest0_5_7
	.long cablest0_6_0,cablest0_6_1,cablest0_6_2,cablest0_6_3,cablest0_6_4,cablest0_6_5,cablest0_6_6,cablest0_6_7
	.long cablest0_7_0,cablest0_7_1,cablest0_7_2,cablest0_7_3,cablest0_7_4,cablest0_7_5,cablest0_7_6,cablest0_7_7
	.long cablest0_8_0,cablest0_8_1,cablest0_8_2,cablest0_8_3,cablest0_8_4,cablest0_8_5,cablest0_8_6,cablest0_8_7
	.long cablest0_9_0,cablest0_9_1,cablest0_9_2,cablest0_9_3,cablest0_9_4,cablest0_9_5,cablest0_9_6,cablest0_9_7
	.long cablest0_10_0,cablest0_10_1,cablest0_10_2,cablest0_10_3,cablest0_10_4,cablest0_10_5,cablest0_10_6,cablest0_10_7
	.long cablest0_11_0,cablest0_11_1,cablest0_11_2,cablest0_11_3,cablest0_11_4,cablest0_11_5,cablest0_11_6,cablest0_11_7
	.long cablest0_12_0,cablest0_12_1,cablest0_12_2,cablest0_12_3,cablest0_12_4,cablest0_12_5,cablest0_12_6,cablest0_12_7
	.long cablest0_13_0,cablest0_13_1,cablest0_13_2,cablest0_13_3,cablest0_13_4,cablest0_13_5,cablest0_13_6,cablest0_13_7
	.long cablest0_14_0,cablest0_14_1,cablest0_14_2,cablest0_14_3,cablest0_14_4,cablest0_14_5,cablest0_14_6,cablest0_14_7
	.long cablest0_15_0,cablest0_15_1,cablest0_15_2,cablest0_15_3,cablest0_15_4,cablest0_15_5,cablest0_15_6,cablest0_15_7
	.long cablest0_16_0,cablest0_16_1,cablest0_16_2,cablest0_16_3,cablest0_16_4,cablest0_16_5,cablest0_16_6,cablest0_16_7
	.long cablest1_0_0,cablest1_0_1,cablest1_0_2,cablest1_0_3,cablest1_0_4,cablest1_0_5,cablest1_0_6,cablest1_0_7
	.long cablest1_1_0,cablest1_1_1,cablest1_1_2,cablest1_1_3,cablest1_1_4,cablest1_1_5,cablest1_1_6,cablest1_1_7
	.long cablest1_2_0,cablest1_2_1,cablest1_2_2,cablest1_2_3,cablest1_2_4,cablest1_2_5,cablest1_2_6,cablest1_2_7
	.long cablest1_3_0,cablest1_3_1,cablest1_3_2,cablest1_3_3,cablest1_3_4,cablest1_3_5,cablest1_3_6,cablest1_3_7
	.long cablest1_4_0,cablest1_4_1,cablest1_4_2,cablest1_4_3,cablest1_4_4,cablest1_4_5,cablest1_4_6,cablest1_4_7
	.long cablest1_5_0,cablest1_5_1,cablest1_5_2,cablest1_5_3,cablest1_5_4,cablest1_5_5,cablest1_5_6,cablest1_5_7
	.long cablest1_6_0,cablest1_6_1,cablest1_6_2,cablest1_6_3,cablest1_6_4,cablest1_6_5,cablest1_6_6,cablest1_6_7
	.long cablest1_7_0,cablest1_7_1,cablest1_7_2,cablest1_7_3,cablest1_7_4,cablest1_7_5,cablest1_7_6,cablest1_7_7
	.long cablest1_8_0,cablest1_8_1,cablest1_8_2,cablest1_8_3,cablest1_8_4,cablest1_8_5,cablest1_8_6,cablest1_8_7
	.long cablest1_9_0,cablest1_9_1,cablest1_9_2,cablest1_9_3,cablest1_9_4,cablest1_9_5,cablest1_9_6,cablest1_9_7
	.long cablest1_10_0,cablest1_10_1,cablest1_10_2,cablest1_10_3,cablest1_10_4,cablest1_10_5,cablest1_10_6,cablest1_10_7
	.long cablest1_11_0,cablest1_11_1,cablest1_11_2,cablest1_11_3,cablest1_11_4,cablest1_11_5,cablest1_11_6,cablest1_11_7
	.long cablest1_12_0,cablest1_12_1,cablest1_12_2,cablest1_12_3,cablest1_12_4,cablest1_12_5,cablest1_12_6,cablest1_12_7
	.long cablest1_13_0,cablest1_13_1,cablest1_13_2,cablest1_13_3,cablest1_13_4,cablest1_13_5,cablest1_13_6,cablest1_13_7
	.long cablest1_14_0,cablest1_14_1,cablest1_14_2,cablest1_14_3,cablest1_14_4,cablest1_14_5,cablest1_14_6,cablest1_14_7
	.long cablest1_15_0,cablest1_15_1,cablest1_15_2,cablest1_15_3,cablest1_15_4,cablest1_15_5,cablest1_15_6,cablest1_15_7
	.long cablest1_16_0,cablest1_16_1,cablest1_16_2,cablest1_16_3,cablest1_16_4,cablest1_16_5,cablest1_16_6,cablest1_16_7
	.long steelsf0_0_0,steelsf0_0_1,steelsf0_0_2,steelsf0_0_3,steelsf0_0_4,steelsf0_0_5,steelsf0_0_6,steelsf0_0_7
	.long steelsf0_1_0,steelsf0_1_1,steelsf0_1_2,steelsf0_1_3,steelsf0_1_4,steelsf0_1_5,steelsf0_1_6,steelsf0_1_7
	.long steelsf0_2_0,steelsf0_2_1,steelsf0_2_2,steelsf0_2_3,steelsf0_2_4,steelsf0_2_5,steelsf0_2_6,steelsf0_2_7
	.long steelsf0_3_0,steelsf0_3_1,steelsf0_3_2,steelsf0_3_3,steelsf0_3_4,steelsf0_3_5,steelsf0_3_6,steelsf0_3_7
	.long steelsf0_4_0,steelsf0_4_1,steelsf0_4_2,steelsf0_4_3,steelsf0_4_4,steelsf0_4_5,steelsf0_4_6,steelsf0_4_7
	.long steelsf0_5_0,steelsf0_5_1,steelsf0_5_2,steelsf0_5_3,steelsf0_5_4,steelsf0_5_5,steelsf0_5_6,steelsf0_5_7
	.long steelsf0_6_0,steelsf0_6_1,steelsf0_6_2,steelsf0_6_3,steelsf0_6_4,steelsf0_6_5,steelsf0_6_6,steelsf0_6_7
	.long steelsf0_7_0,steelsf0_7_1,steelsf0_7_2,steelsf0_7_3,steelsf0_7_4,steelsf0_7_5,steelsf0_7_6,steelsf0_7_7
	.long steelsf0_8_0,steelsf0_8_1,steelsf0_8_2,steelsf0_8_3,steelsf0_8_4,steelsf0_8_5,steelsf0_8_6,steelsf0_8_7
	.long steelsf0_9_0,steelsf0_9_1,steelsf0_9_2,steelsf0_9_3,steelsf0_9_4,steelsf0_9_5,steelsf0_9_6,steelsf0_9_7
	.long steelsf0_10_0,steelsf0_10_1,steelsf0_10_2,steelsf0_10_3,steelsf0_10_4,steelsf0_10_5,steelsf0_10_6,steelsf0_10_7
	.long steelsf0_11_0,steelsf0_11_1,steelsf0_11_2,steelsf0_11_3,steelsf0_11_4,steelsf0_11_5,steelsf0_11_6,steelsf0_11_7
	.long steelsf0_12_0,steelsf0_12_1,steelsf0_12_2,steelsf0_12_3,steelsf0_12_4,steelsf0_12_5,steelsf0_12_6,steelsf0_12_7
	.long steelsf0_13_0,steelsf0_13_1,steelsf0_13_2,steelsf0_13_3,steelsf0_13_4,steelsf0_13_5,steelsf0_13_6,steelsf0_13_7
	.long steelsf0_14_0,steelsf0_14_1,steelsf0_14_2,steelsf0_14_3,steelsf0_14_4,steelsf0_14_5,steelsf0_14_6,steelsf0_14_7
	.long steelsf0_15_0,steelsf0_15_1,steelsf0_15_2,steelsf0_15_3,steelsf0_15_4,steelsf0_15_5,steelsf0_15_6,steelsf0_15_7
	.long steelsf0_16_0,steelsf0_16_1,steelsf0_16_2,steelsf0_16_3,steelsf0_16_4,steelsf0_16_5,steelsf0_16_6,steelsf0_16_7
	.long steelsf1_0_0,steelsf1_0_1,steelsf1_0_2,steelsf1_0_3,steelsf1_0_4,steelsf1_0_5,steelsf1_0_6,steelsf1_0_7
	.long steelsf1_1_0,steelsf1_1_1,steelsf1_1_2,steelsf1_1_3,steelsf1_1_4,steelsf1_1_5,steelsf1_1_6,steelsf1_1_7
	.long steelsf1_2_0,steelsf1_2_1,steelsf1_2_2,steelsf1_2_3,steelsf1_2_4,steelsf1_2_5,steelsf1_2_6,steelsf1_2_7
	.long steelsf1_3_0,steelsf1_3_1,steelsf1_3_2,steelsf1_3_3,steelsf1_3_4,steelsf1_3_5,steelsf1_3_6,steelsf1_3_7
	.long steelsf1_4_0,steelsf1_4_1,steelsf1_4_2,steelsf1_4_3,steelsf1_4_4,steelsf1_4_5,steelsf1_4_6,steelsf1_4_7
	.long steelsf1_5_0,steelsf1_5_1,steelsf1_5_2,steelsf1_5_3,steelsf1_5_4,steelsf1_5_5,steelsf1_5_6,steelsf1_5_7
	.long steelsf1_6_0,steelsf1_6_1,steelsf1_6_2,steelsf1_6_3,steelsf1_6_4,steelsf1_6_5,steelsf1_6_6,steelsf1_6_7
	.long steelsf1_7_0,steelsf1_7_1,steelsf1_7_2,steelsf1_7_3,steelsf1_7_4,steelsf1_7_5,steelsf1_7_6,steelsf1_7_7
	.long steelsf1_8_0,steelsf1_8_1,steelsf1_8_2,steelsf1_8_3,steelsf1_8_4,steelsf1_8_5,steelsf1_8_6,steelsf1_8_7
	.long steelsf1_9_0,steelsf1_9_1,steelsf1_9_2,steelsf1_9_3,steelsf1_9_4,steelsf1_9_5,steelsf1_9_6,steelsf1_9_7
	.long steelsf1_10_0,steelsf1_10_1,steelsf1_10_2,steelsf1_10_3,steelsf1_10_4,steelsf1_10_5,steelsf1_10_6,steelsf1_10_7
	.long steelsf1_11_0,steelsf1_11_1,steelsf1_11_2,steelsf1_11_3,steelsf1_11_4,steelsf1_11_5,steelsf1_11_6,steelsf1_11_7
	.long steelsf1_12_0,steelsf1_12_1,steelsf1_12_2,steelsf1_12_3,steelsf1_12_4,steelsf1_12_5,steelsf1_12_6,steelsf1_12_7
	.long steelsf1_13_0,steelsf1_13_1,steelsf1_13_2,steelsf1_13_3,steelsf1_13_4,steelsf1_13_5,steelsf1_13_6,steelsf1_13_7
	.long steelsf1_14_0,steelsf1_14_1,steelsf1_14_2,steelsf1_14_3,steelsf1_14_4,steelsf1_14_5,steelsf1_14_6,steelsf1_14_7
	.long steelsf1_15_0,steelsf1_15_1,steelsf1_15_2,steelsf1_15_3,steelsf1_15_4,steelsf1_15_5,steelsf1_15_6,steelsf1_15_7
	.long steelsf1_16_0,steelsf1_16_1,steelsf1_16_2,steelsf1_16_3,steelsf1_16_4,steelsf1_16_5,steelsf1_16_6,steelsf1_16_7
	.long thicksf0_0_0,thicksf0_0_1,thicksf0_0_2,thicksf0_0_3,thicksf0_0_4,thicksf0_0_5,thicksf0_0_6,thicksf0_0_7
	.long thicksf0_1_0,thicksf0_1_1,thicksf0_1_2,thicksf0_1_3,thicksf0_1_4,thicksf0_1_5,thicksf0_1_6,thicksf0_1_7
	.long thicksf0_2_0,thicksf0_2_1,thicksf0_2_2,thicksf0_2_3,thicksf0_2_4,thicksf0_2_5,thicksf0_2_6,thicksf0_2_7
	.long thicksf0_3_0,thicksf0_3_1,thicksf0_3_2,thicksf0_3_3,thicksf0_3_4,thicksf0_3_5,thicksf0_3_6,thicksf0_3_7
	.long thicksf0_4_0,thicksf0_4_1,thicksf0_4_2,thicksf0_4_3,thicksf0_4_4,thicksf0_4_5,thicksf0_4_6,thicksf0_4_7
	.long thicksf0_5_0,thicksf0_5_1,thicksf0_5_2,thicksf0_5_3,thicksf0_5_4,thicksf0_5_5,thicksf0_5_6,thicksf0_5_7
	.long thicksf0_6_0,thicksf0_6_1,thicksf0_6_2,thicksf0_6_3,thicksf0_6_4,thicksf0_6_5,thicksf0_6_6,thicksf0_6_7
	.long thicksf0_7_0,thicksf0_7_1,thicksf0_7_2,thicksf0_7_3,thicksf0_7_4,thicksf0_7_5,thicksf0_7_6,thicksf0_7_7
	.long thicksf0_8_0,thicksf0_8_1,thicksf0_8_2,thicksf0_8_3,thicksf0_8_4,thicksf0_8_5,thicksf0_8_6,thicksf0_8_7
	.long thicksf0_9_0,thicksf0_9_1,thicksf0_9_2,thicksf0_9_3,thicksf0_9_4,thicksf0_9_5,thicksf0_9_6,thicksf0_9_7
	.long thicksf0_10_0,thicksf0_10_1,thicksf0_10_2,thicksf0_10_3,thicksf0_10_4,thicksf0_10_5,thicksf0_10_6,thicksf0_10_7
	.long thicksf0_11_0,thicksf0_11_1,thicksf0_11_2,thicksf0_11_3,thicksf0_11_4,thicksf0_11_5,thicksf0_11_6,thicksf0_11_7
	.long thicksf0_12_0,thicksf0_12_1,thicksf0_12_2,thicksf0_12_3,thicksf0_12_4,thicksf0_12_5,thicksf0_12_6,thicksf0_12_7
	.long thicksf0_13_0,thicksf0_13_1,thicksf0_13_2,thicksf0_13_3,thicksf0_13_4,thicksf0_13_5,thicksf0_13_6,thicksf0_13_7
	.long thicksf0_14_0,thicksf0_14_1,thicksf0_14_2,thicksf0_14_3,thicksf0_14_4,thicksf0_14_5,thicksf0_14_6,thicksf0_14_7
	.long thicksf0_15_0,thicksf0_15_1,thicksf0_15_2,thicksf0_15_3,thicksf0_15_4,thicksf0_15_5,thicksf0_15_6,thicksf0_15_7
	.long thicksf0_16_0,thicksf0_16_1,thicksf0_16_2,thicksf0_16_3,thicksf0_16_4,thicksf0_16_5,thicksf0_16_6,thicksf0_16_7
	.long thicksf1_0_0,thicksf1_0_1,thicksf1_0_2,thicksf1_0_3,thicksf1_0_4,thicksf1_0_5,thicksf1_0_6,thicksf1_0_7
	.long thicksf1_1_0,thicksf1_1_1,thicksf1_1_2,thicksf1_1_3,thicksf1_1_4,thicksf1_1_5,thicksf1_1_6,thicksf1_1_7
	.long thicksf1_2_0,thicksf1_2_1,thicksf1_2_2,thicksf1_2_3,thicksf1_2_4,thicksf1_2_5,thicksf1_2_6,thicksf1_2_7
	.long thicksf1_3_0,thicksf1_3_1,thicksf1_3_2,thicksf1_3_3,thicksf1_3_4,thicksf1_3_5,thicksf1_3_6,thicksf1_3_7
	.long thicksf1_4_0,thicksf1_4_1,thicksf1_4_2,thicksf1_4_3,thicksf1_4_4,thicksf1_4_5,thicksf1_4_6,thicksf1_4_7
	.long thicksf1_5_0,thicksf1_5_1,thicksf1_5_2,thicksf1_5_3,thicksf1_5_4,thicksf1_5_5,thicksf1_5_6,thicksf1_5_7
	.long thicksf1_6_0,thicksf1_6_1,thicksf1_6_2,thicksf1_6_3,thicksf1_6_4,thicksf1_6_5,thicksf1_6_6,thicksf1_6_7
	.long thicksf1_7_0,thicksf1_7_1,thicksf1_7_2,thicksf1_7_3,thicksf1_7_4,thicksf1_7_5,thicksf1_7_6,thicksf1_7_7
	.long thicksf1_8_0,thicksf1_8_1,thicksf1_8_2,thicksf1_8_3,thicksf1_8_4,thicksf1_8_5,thicksf1_8_6,thicksf1_8_7
	.long thicksf1_9_0,thicksf1_9_1,thicksf1_9_2,thicksf1_9_3,thicksf1_9_4,thicksf1_9_5,thicksf1_9_6,thicksf1_9_7
	.long thicksf1_10_0,thicksf1_10_1,thicksf1_10_2,thicksf1_10_3,thicksf1_10_4,thicksf1_10_5,thicksf1_10_6,thicksf1_10_7
	.long thicksf1_11_0,thicksf1_11_1,thicksf1_11_2,thicksf1_11_3,thicksf1_11_4,thicksf1_11_5,thicksf1_11_6,thicksf1_11_7
	.long thicksf1_12_0,thicksf1_12_1,thicksf1_12_2,thicksf1_12_3,thicksf1_12_4,thicksf1_12_5,thicksf1_12_6,thicksf1_12_7
	.long thicksf1_13_0,thicksf1_13_1,thicksf1_13_2,thicksf1_13_3,thicksf1_13_4,thicksf1_13_5,thicksf1_13_6,thicksf1_13_7
	.long thicksf1_14_0,thicksf1_14_1,thicksf1_14_2,thicksf1_14_3,thicksf1_14_4,thicksf1_14_5,thicksf1_14_6,thicksf1_14_7
	.long thicksf1_15_0,thicksf1_15_1,thicksf1_15_2,thicksf1_15_3,thicksf1_15_4,thicksf1_15_5,thicksf1_15_6,thicksf1_15_7
	.long thicksf1_16_0,thicksf1_16_1,thicksf1_16_2,thicksf1_16_3,thicksf1_16_4,thicksf1_16_5,thicksf1_16_6,thicksf1_16_7
	.long goldsf0_0_0,goldsf0_0_1,goldsf0_0_2,goldsf0_0_3,goldsf0_0_4,goldsf0_0_5,goldsf0_0_6,goldsf0_0_7
	.long goldsf0_1_0,goldsf0_1_1,goldsf0_1_2,goldsf0_1_3,goldsf0_1_4,goldsf0_1_5,goldsf0_1_6,goldsf0_1_7
	.long goldsf0_2_0,goldsf0_2_1,goldsf0_2_2,goldsf0_2_3,goldsf0_2_4,goldsf0_2_5,goldsf0_2_6,goldsf0_2_7
	.long goldsf0_3_0,goldsf0_3_1,goldsf0_3_2,goldsf0_3_3,goldsf0_3_4,goldsf0_3_5,goldsf0_3_6,goldsf0_3_7
	.long goldsf0_4_0,goldsf0_4_1,goldsf0_4_2,goldsf0_4_3,goldsf0_4_4,goldsf0_4_5,goldsf0_4_6,goldsf0_4_7
	.long goldsf0_5_0,goldsf0_5_1,goldsf0_5_2,goldsf0_5_3,goldsf0_5_4,goldsf0_5_5,goldsf0_5_6,goldsf0_5_7
	.long goldsf0_6_0,goldsf0_6_1,goldsf0_6_2,goldsf0_6_3,goldsf0_6_4,goldsf0_6_5,goldsf0_6_6,goldsf0_6_7
	.long goldsf0_7_0,goldsf0_7_1,goldsf0_7_2,goldsf0_7_3,goldsf0_7_4,goldsf0_7_5,goldsf0_7_6,goldsf0_7_7
	.long goldsf0_8_0,goldsf0_8_1,goldsf0_8_2,goldsf0_8_3,goldsf0_8_4,goldsf0_8_5,goldsf0_8_6,goldsf0_8_7
	.long goldsf0_9_0,goldsf0_9_1,goldsf0_9_2,goldsf0_9_3,goldsf0_9_4,goldsf0_9_5,goldsf0_9_6,goldsf0_9_7
	.long goldsf0_10_0,goldsf0_10_1,goldsf0_10_2,goldsf0_10_3,goldsf0_10_4,goldsf0_10_5,goldsf0_10_6,goldsf0_10_7
	.long goldsf0_11_0,goldsf0_11_1,goldsf0_11_2,goldsf0_11_3,goldsf0_11_4,goldsf0_11_5,goldsf0_11_6,goldsf0_11_7
	.long goldsf0_12_0,goldsf0_12_1,goldsf0_12_2,goldsf0_12_3,goldsf0_12_4,goldsf0_12_5,goldsf0_12_6,goldsf0_12_7
	.long goldsf0_13_0,goldsf0_13_1,goldsf0_13_2,goldsf0_13_3,goldsf0_13_4,goldsf0_13_5,goldsf0_13_6,goldsf0_13_7
	.long goldsf0_14_0,goldsf0_14_1,goldsf0_14_2,goldsf0_14_3,goldsf0_14_4,goldsf0_14_5,goldsf0_14_6,goldsf0_14_7
	.long goldsf0_15_0,goldsf0_15_1,goldsf0_15_2,goldsf0_15_3,goldsf0_15_4,goldsf0_15_5,goldsf0_15_6,goldsf0_15_7
	.long goldsf0_16_0,goldsf0_16_1,goldsf0_16_2,goldsf0_16_3,goldsf0_16_4,goldsf0_16_5,goldsf0_16_6,goldsf0_16_7
	.long goldsf1_0_0,goldsf1_0_1,goldsf1_0_2,goldsf1_0_3,goldsf1_0_4,goldsf1_0_5,goldsf1_0_6,goldsf1_0_7
	.long goldsf1_1_0,goldsf1_1_1,goldsf1_1_2,goldsf1_1_3,goldsf1_1_4,goldsf1_1_5,goldsf1_1_6,goldsf1_1_7
	.long goldsf1_2_0,goldsf1_2_1,goldsf1_2_2,goldsf1_2_3,goldsf1_2_4,goldsf1_2_5,goldsf1_2_6,goldsf1_2_7
	.long goldsf1_3_0,goldsf1_3_1,goldsf1_3_2,goldsf1_3_3,goldsf1_3_4,goldsf1_3_5,goldsf1_3_6,goldsf1_3_7
	.long goldsf1_4_0,goldsf1_4_1,goldsf1_4_2,goldsf1_4_3,goldsf1_4_4,goldsf1_4_5,goldsf1_4_6,goldsf1_4_7
	.long goldsf1_5_0,goldsf1_5_1,goldsf1_5_2,goldsf1_5_3,goldsf1_5_4,goldsf1_5_5,goldsf1_5_6,goldsf1_5_7
	.long goldsf1_6_0,goldsf1_6_1,goldsf1_6_2,goldsf1_6_3,goldsf1_6_4,goldsf1_6_5,goldsf1_6_6,goldsf1_6_7
	.long goldsf1_7_0,goldsf1_7_1,goldsf1_7_2,goldsf1_7_3,goldsf1_7_4,goldsf1_7_5,goldsf1_7_6,goldsf1_7_7
	.long goldsf1_8_0,goldsf1_8_1,goldsf1_8_2,goldsf1_8_3,goldsf1_8_4,goldsf1_8_5,goldsf1_8_6,goldsf1_8_7
	.long goldsf1_9_0,goldsf1_9_1,goldsf1_9_2,goldsf1_9_3,goldsf1_9_4,goldsf1_9_5,goldsf1_9_6,goldsf1_9_7
	.long goldsf1_10_0,goldsf1_10_1,goldsf1_10_2,goldsf1_10_3,goldsf1_10_4,goldsf1_10_5,goldsf1_10_6,goldsf1_10_7
	.long goldsf1_11_0,goldsf1_11_1,goldsf1_11_2,goldsf1_11_3,goldsf1_11_4,goldsf1_11_5,goldsf1_11_6,goldsf1_11_7
	.long goldsf1_12_0,goldsf1_12_1,goldsf1_12_2,goldsf1_12_3,goldsf1_12_4,goldsf1_12_5,goldsf1_12_6,goldsf1_12_7
	.long goldsf1_13_0,goldsf1_13_1,goldsf1_13_2,goldsf1_13_3,goldsf1_13_4,goldsf1_13_5,goldsf1_13_6,goldsf1_13_7
	.long goldsf1_14_0,goldsf1_14_1,goldsf1_14_2,goldsf1_14_3,goldsf1_14_4,goldsf1_14_5,goldsf1_14_6,goldsf1_14_7
	.long goldsf1_15_0,goldsf1_15_1,goldsf1_15_2,goldsf1_15_3,goldsf1_15_4,goldsf1_15_5,goldsf1_15_6,goldsf1_15_7
	.long goldsf1_16_0,goldsf1_16_1,goldsf1_16_2,goldsf1_16_3,goldsf1_16_4,goldsf1_16_5,goldsf1_16_6,goldsf1_16_7
	.long cablesf0_0_0,cablesf0_0_1,cablesf0_0_2,cablesf0_0_3,cablesf0_0_4,cablesf0_0_5,cablesf0_0_6,cablesf0_0_7
	.long cablesf0_1_0,cablesf0_1_1,cablesf0_1_2,cablesf0_1_3,cablesf0_1_4,cablesf0_1_5,cablesf0_1_6,cablesf0_1_7
	.long cablesf0_2_0,cablesf0_2_1,cablesf0_2_2,cablesf0_2_3,cablesf0_2_4,cablesf0_2_5,cablesf0_2_6,cablesf0_2_7
	.long cablesf0_3_0,cablesf0_3_1,cablesf0_3_2,cablesf0_3_3,cablesf0_3_4,cablesf0_3_5,cablesf0_3_6,cablesf0_3_7
	.long cablesf0_4_0,cablesf0_4_1,cablesf0_4_2,cablesf0_4_3,cablesf0_4_4,cablesf0_4_5,cablesf0_4_6,cablesf0_4_7
	.long cablesf0_5_0,cablesf0_5_1,cablesf0_5_2,cablesf0_5_3,cablesf0_5_4,cablesf0_5_5,cablesf0_5_6,cablesf0_5_7
	.long cablesf0_6_0,cablesf0_6_1,cablesf0_6_2,cablesf0_6_3,cablesf0_6_4,cablesf0_6_5,cablesf0_6_6,cablesf0_6_7
	.long cablesf0_7_0,cablesf0_7_1,cablesf0_7_2,cablesf0_7_3,cablesf0_7_4,cablesf0_7_5,cablesf0_7_6,cablesf0_7_7
	.long cablesf0_8_0,cablesf0_8_1,cablesf0_8_2,cablesf0_8_3,cablesf0_8_4,cablesf0_8_5,cablesf0_8_6,cablesf0_8_7
	.long cablesf0_9_0,cablesf0_9_1,cablesf0_9_2,cablesf0_9_3,cablesf0_9_4,cablesf0_9_5,cablesf0_9_6,cablesf0_9_7
	.long cablesf0_10_0,cablesf0_10_1,cablesf0_10_2,cablesf0_10_3,cablesf0_10_4,cablesf0_10_5,cablesf0_10_6,cablesf0_10_7
	.long cablesf0_11_0,cablesf0_11_1,cablesf0_11_2,cablesf0_11_3,cablesf0_11_4,cablesf0_11_5,cablesf0_11_6,cablesf0_11_7
	.long cablesf0_12_0,cablesf0_12_1,cablesf0_12_2,cablesf0_12_3,cablesf0_12_4,cablesf0_12_5,cablesf0_12_6,cablesf0_12_7
	.long cablesf0_13_0,cablesf0_13_1,cablesf0_13_2,cablesf0_13_3,cablesf0_13_4,cablesf0_13_5,cablesf0_13_6,cablesf0_13_7
	.long cablesf0_14_0,cablesf0_14_1,cablesf0_14_2,cablesf0_14_3,cablesf0_14_4,cablesf0_14_5,cablesf0_14_6,cablesf0_14_7
	.long cablesf0_15_0,cablesf0_15_1,cablesf0_15_2,cablesf0_15_3,cablesf0_15_4,cablesf0_15_5,cablesf0_15_6,cablesf0_15_7
	.long cablesf0_16_0,cablesf0_16_1,cablesf0_16_2,cablesf0_16_3,cablesf0_16_4,cablesf0_16_5,cablesf0_16_6,cablesf0_16_7
	.long cablesf1_0_0,cablesf1_0_1,cablesf1_0_2,cablesf1_0_3,cablesf1_0_4,cablesf1_0_5,cablesf1_0_6,cablesf1_0_7
	.long cablesf1_1_0,cablesf1_1_1,cablesf1_1_2,cablesf1_1_3,cablesf1_1_4,cablesf1_1_5,cablesf1_1_6,cablesf1_1_7
	.long cablesf1_2_0,cablesf1_2_1,cablesf1_2_2,cablesf1_2_3,cablesf1_2_4,cablesf1_2_5,cablesf1_2_6,cablesf1_2_7
	.long cablesf1_3_0,cablesf1_3_1,cablesf1_3_2,cablesf1_3_3,cablesf1_3_4,cablesf1_3_5,cablesf1_3_6,cablesf1_3_7
	.long cablesf1_4_0,cablesf1_4_1,cablesf1_4_2,cablesf1_4_3,cablesf1_4_4,cablesf1_4_5,cablesf1_4_6,cablesf1_4_7
	.long cablesf1_5_0,cablesf1_5_1,cablesf1_5_2,cablesf1_5_3,cablesf1_5_4,cablesf1_5_5,cablesf1_5_6,cablesf1_5_7
	.long cablesf1_6_0,cablesf1_6_1,cablesf1_6_2,cablesf1_6_3,cablesf1_6_4,cablesf1_6_5,cablesf1_6_6,cablesf1_6_7
	.long cablesf1_7_0,cablesf1_7_1,cablesf1_7_2,cablesf1_7_3,cablesf1_7_4,cablesf1_7_5,cablesf1_7_6,cablesf1_7_7
	.long cablesf1_8_0,cablesf1_8_1,cablesf1_8_2,cablesf1_8_3,cablesf1_8_4,cablesf1_8_5,cablesf1_8_6,cablesf1_8_7
	.long cablesf1_9_0,cablesf1_9_1,cablesf1_9_2,cablesf1_9_3,cablesf1_9_4,cablesf1_9_5,cablesf1_9_6,cablesf1_9_7
	.long cablesf1_10_0,cablesf1_10_1,cablesf1_10_2,cablesf1_10_3,cablesf1_10_4,cablesf1_10_5,cablesf1_10_6,cablesf1_10_7
	.long cablesf1_11_0,cablesf1_11_1,cablesf1_11_2,cablesf1_11_3,cablesf1_11_4,cablesf1_11_5,cablesf1_11_6,cablesf1_11_7
	.long cablesf1_12_0,cablesf1_12_1,cablesf1_12_2,cablesf1_12_3,cablesf1_12_4,cablesf1_12_5,cablesf1_12_6,cablesf1_12_7
	.long cablesf1_13_0,cablesf1_13_1,cablesf1_13_2,cablesf1_13_3,cablesf1_13_4,cablesf1_13_5,cablesf1_13_6,cablesf1_13_7
	.long cablesf1_14_0,cablesf1_14_1,cablesf1_14_2,cablesf1_14_3,cablesf1_14_4,cablesf1_14_5,cablesf1_14_6,cablesf1_14_7
	.long cablesf1_15_0,cablesf1_15_1,cablesf1_15_2,cablesf1_15_3,cablesf1_15_4,cablesf1_15_5,cablesf1_15_6,cablesf1_15_7
	.long cablesf1_16_0,cablesf1_16_1,cablesf1_16_2,cablesf1_16_3,cablesf1_16_4,cablesf1_16_5,cablesf1_16_6,cablesf1_16_7
