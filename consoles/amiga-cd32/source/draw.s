| the inner loops: land and walls column by column, two points wide, and the way from bytes to the eight planes
	.set HORIZON,84
	.set VIEW,208
	.set FAR_N,50
	.text
	.globl land_column,wall_column,wall_double,planes_akiko,copy_lines
| land_column(place on the map: y and x with 8 bits behind the point, step, the row below the picture, height of the eye)
land_column:
	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 48(%sp),%d0
	move.l 52(%sp),%d3
	move.l 56(%sp),%a2
	move.l 60(%sp),%d6
	lea assets+OFF_L,%a0
	lea assets+OFF_S,%a1
	lea assets+OFF_C,%a3
	move.w #VIEW-HORIZON,%d4	| as low as this it isn't drawn yet
	.macro PART n
	moveq #\n-1,%d7
1:	move.l %d0,%d1
	swap %d1
	move.w %d0,%d2
	lsr.w #8,%d2
	move.b %d2,%d1
	add.l %d3,%d0
	move.w (%a0,%d1.w*2),%d1	| height and colour
	moveq #0,%d5
	move.b %d1,%d5
	lsr.w #8,%d1
	neg.w %d1
	add.w %d6,%d1
	muls.w (%a1)+,%d1
	asr.l #8,%d1
	cmp.w %d4,%d1
	bge.s 4f
	add.w (%a1),%d5
	move.w (%a3,%d5.w*2),%d5
	cmp.w #-HORIZON,%d1
	bge.s 2f
	move.w #-HORIZON,%d1
	cmp.w %d1,%d4
	beq.s 4f
2:	sub.w %d1,%d4
	subq.w #1,%d4
3:	lea -320(%a2),%a2
	move.w %d5,(%a2)
	dbra %d4,3b
	move.w %d1,%d4
4:	addq.l #2,%a1
	dbra %d7,1b
	.endm
	PART 10
	add.l %d3,%d3
	PART 16
	add.l %d3,%d3
	PART 16
	add.l %d3,%d3
	PART 8
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| wall_column(to, column of the wall, light, rows, first row of the wall and step with 16 bits behind the point)
wall_column:
	movem.l %d2-%d5/%a2,-(%sp)
	move.l 24(%sp),%a2
	move.l 28(%sp),%a0
	move.l 32(%sp),%a1
	move.l 36(%sp),%d5
	move.l 40(%sp),%d0
	move.l 44(%sp),%d1
	swap %d0
	swap %d1
	move.w %d1,%d3
	clr.w %d1
	moveq #0,%d2
	subq.w #1,%d5
	bmi.s 2f
1:	move.b (%a0,%d0.w),%d2
	move.w (%a1,%d2.w*2),(%a2)
	lea 320(%a2),%a2
	add.l %d1,%d0
	addx.w %d3,%d0
	dbra %d5,1b
2:	movem.l (%sp)+,%d2-%d5/%a2
	rts
| the same for near walls, where two rows always show the same point
wall_double:
	movem.l %d2-%d5/%a2,-(%sp)
	move.l 24(%sp),%a2
	move.l 28(%sp),%a0
	move.l 32(%sp),%a1
	move.l 36(%sp),%d5
	move.l 40(%sp),%d0
	move.l 44(%sp),%d1
	add.l %d1,%d1
	lsr.l #1,%d5
	swap %d0
	swap %d1
	move.w %d1,%d3
	clr.w %d1
	moveq #0,%d2
	subq.w #1,%d5
	bmi.s 2f
1:	move.b (%a0,%d0.w),%d2
	move.w (%a1,%d2.w*2),%d4
	move.w %d4,(%a2)
	move.w %d4,320(%a2)
	lea 640(%a2),%a2
	add.l %d1,%d0
	addx.w %d3,%d0
	dbra %d5,1b
2:	movem.l (%sp)+,%d2-%d5/%a2
	rts
| planes_akiko(from, to, rows of 320 points): the CD32's chip turns 32 bytes into 8 planes
planes_akiko:
	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 48(%sp),%a0
	move.l 52(%sp),%a2
	move.l 56(%sp),%a4
	lea 0xB80038,%a1
1:	lea 40(%a2),%a3
2:	movem.l (%a0)+,%d0-%d7
	move.l %d0,(%a1)
	move.l %d1,(%a1)
	move.l %d2,(%a1)
	move.l %d3,(%a1)
	move.l %d4,(%a1)
	move.l %d5,(%a1)
	move.l %d6,(%a1)
	move.l %d7,(%a1)
	move.l (%a1),(%a2)+
	move.l (%a1),60(%a2)
	move.l (%a1),124(%a2)
	move.l (%a1),188(%a2)
	move.l (%a1),252(%a2)
	move.l (%a1),316(%a2)
	move.l (%a1),380(%a2)
	move.l (%a1),444(%a2)
	cmp.l %a3,%a2
	bne.s 2b
	lea 472(%a2),%a2
	subq.l #1,%a4
	tst.l %a4
	bne.s 1b
	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts
| copy_lines(from, to, number of 32 bytes)
copy_lines:
	movem.l %d2-%d7/%a2-%a4,-(%sp)
	move.l 40(%sp),%a0
	move.l 44(%sp),%a1
	move.l 48(%sp),%a4
1:	movem.l (%a0)+,%d0-%d7
	movem.l %d0-%d7,(%a1)
	lea 32(%a1),%a1
	subq.l #1,%a4
	tst.l %a4
	bne.s 1b
	movem.l (%sp)+,%d2-%d7/%a2-%a4
	rts
