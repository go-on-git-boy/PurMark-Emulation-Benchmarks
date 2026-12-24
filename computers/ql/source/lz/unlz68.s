| unlz68.s : unpacks what lz.c made, 68000. a0 = packed data, a1 = where to. Uses d0 to d2, a2
unlz:	moveq #-128,%d0
lzrun:	bsr.s lzlen
1:	move.b (%a0)+,(%a1)+
	subq.w #1,%d1
	bne.s 1b
	bsr.s lzbit
	bcs.s lznew
	bsr.s lzlen		| the same distance again
lzcopy:	lea (%a1,%d2.l),%a2
1:	move.b (%a2)+,(%a1)+
	subq.w #1,%d1
	bne.s 1b
	bsr.s lzbit
	bcc.s lzrun
lznew:	bsr.s lzlen
	cmp.w #256,%d1
	beq.s lzend
	subq.w #1,%d1
	moveq #0,%d2
	move.w %d1,%d2
	lsl.w #8,%d2
	move.b (%a0)+,%d2
	not.l %d2
	bsr.s lzlen
	addq.w #1,%d1
	bra.s lzcopy
lzlen:	moveq #1,%d1		| a length to d1
1:	bsr.s lzbit
	bcs.s lzend
	bsr.s lzbit
	addx.w %d1,%d1
	bra.s 1b
lzbit:	add.b %d0,%d0		| the next bit to C and X; the last 1 in d0 marks its end
	bne.s lzend
	move.b (%a0)+,%d0
	addx.b %d0,%d0
lzend:	rts
