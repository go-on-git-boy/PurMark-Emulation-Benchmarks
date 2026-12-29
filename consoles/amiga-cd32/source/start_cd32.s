| The game begins here, wherever it was loaded: by the disc's own start program (then 8(sp) holds CD32CD32) or as a program of AmigaDOS
	.section .start,"ax"
	.globl _start
_start:	bra.w first
first:	cmp.l #0xCD32CD32,8(%sp)
	beq.s go
	move.l 4.w,%a6			| AmigaDOS: no other programs any more, the picture back to a plain one
	jsr -132(%a6)
	lea gfx(%pc),%a1
	moveq #0,%d0
	jsr -552(%a6)
	tst.l %d0
	beq.s 1f
	move.l %d0,%a6
	sub.l %a1,%a1
	jsr -222(%a6)
	jsr -270(%a6)
	jsr -270(%a6)
1:	move.l 4.w,%a6
	lea go(%pc),%a5
	jsr -30(%a6)			| goes on with all rights
	rts
gfx:	.asciz "graphics.library"
	.even
go:	move.w #0x2700,%sr
	lea 0xDFF000,%a5
	move.w #0x7FFF,%d0
	move.w %d0,0x9A(%a5)
	move.w %d0,0x9C(%a5)
	move.w %d0,0x96(%a5)
	moveq #0,%d0
	movec %d0,%vbr
	lea _start(%pc),%a0		| the mover goes to 400, everything else to 1000
	lea mover(%pc),%a1
	lea 0x400.w,%a2
	moveq #15,%d0
2:	move.l (%a1)+,(%a2)+
	dbra %d0,2b
	move.l #_image,%d1
	jmp 0x400.w
mover:	lea 0x1000.w,%a1
	lsr.l #2,%d1
3:	move.l (%a0)+,(%a1)+
	subq.l #1,%d1
	bne.s 3b
	moveq #9,%d0
	movec %d0,%cacr
	jmp there.l
	.align 4
there:	lea __bss,%a0
	move.l #__bss_n,%d0
4:	clr.l (%a0)+
	subq.l #1,%d0
	bne.s 4b
	lea stack_top,%sp
	jsr main
5:	bra.s 5b
	.text
	.globl irq_picture,irq_sound,irq_other,fault,unpack,to_planes
fault:	move.w #0x0200,0xDFF100	| shows what went wrong, as numbers in memory at 300
	movem.l %d0-%a7,0x300.w
	move.l (%sp),0x340.w
	move.l 4(%sp),0x344.w
1:	move.w #0xF00,0xDFF180
	bra.s 1b
irq_picture:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0070,0xDFF09C
	move.w #0x0070,0xDFF09C
	jsr picture_begins
	movem.l (%sp)+,%d0-%d1/%a0-%a1
irq_other:
	rte
irq_sound:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0780,0xDFF09C
	move.w #0x0780,0xDFF09C
	jsr sound_goes_on
	movem.l (%sp)+,%d0-%d1/%a0-%a1
	rte

| unpack(codes, own picture, the last picture, end of the own picture). The codes are in pack_cd32.c
	.align 4
unpack:	movem.l %d2-%d7/%a2-%a6,-(%sp)
	move.l 48(%sp),%a0
	move.l 52(%sp),%a1
	move.l 56(%sp),%a2
	move.l 60(%sp),%a4
	sub.l %a1,%a2			| from a place here to the same place in the last picture
	moveq #3,%d5
	moveq #0x3F,%d6
next:	cmp.l %a4,%a1
	bcc.w done
	moveq #0,%d0
	move.b (%a0)+,%d0
	bmi.s high
	bclr #6,%d0
	bne.s stay
	addq.w #1,%d0			| new points
	move.l %a0,%a3
	add.l %d0,%a0
	bra.s copy
stay:	cmp.w %d6,%d0
	beq.s 1f
	lea 1(%a1,%d0.w),%a1
	bra.s next
1:	move.w (%a0)+,%d0
	add.l %d0,%a1
	bra.s next
high:	bclr #7,%d0
	bclr #6,%d0
	bne.w fill
	cmp.w %d6,%d0
	beq.s 1f
	addq.w #3,%d0
	bra.s 2f
1:	move.w (%a0)+,%d0
2:	move.w (%a0)+,%a3		| how far away in the last picture
	add.l %a1,%a3
	add.l %a2,%a3
copy:	cmp.w #12,%d0			| d0 points from a3 to a1
	bcs.s few
	move.l %a1,%d1			| first to a whole long word
	neg.w %d1
	and.w %d5,%d1
	beq.s 2f
	sub.w %d1,%d0
	subq.w #1,%d1
1:	move.b (%a3)+,(%a1)+
	dbra %d1,1b
2:	move.w %d0,%d1
	lsr.w #5,%d1			| 32 at a time
	bra.s 4f
3:	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
4:	dbra %d1,3b
	moveq #28,%d1
	and.w %d0,%d1
	lsr.w #1,%d1
	neg.w %d1
	jmp 5f(%pc,%d1.w)
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
	move.l (%a3)+,(%a1)+
5:	and.w %d5,%d0
few:	neg.w %d0
	add.w %d0,%d0
	jmp 6f(%pc,%d0.w)
	.rept 11
	move.b (%a3)+,(%a1)+
	.endr
6:	bra.w next
fill:	cmp.w %d6,%d0
	beq.s 1f
	addq.w #3,%d0
	bra.s 2f
1:	move.w (%a0)+,%d0
2:	moveq #0,%d2
	move.b (%a0)+,%d2
	move.b %d2,%d3
	lsl.w #8,%d2
	move.b %d3,%d2
	cmp.w #12,%d0
	bcs.s 8f
	move.w %d2,%d3
	swap %d2
	move.w %d3,%d2
	move.l %a1,%d1
	neg.w %d1
	and.w %d5,%d1
	beq.s 4f
	sub.w %d1,%d0
	subq.w #1,%d1
3:	move.b %d2,(%a1)+
	dbra %d1,3b
4:	move.w %d0,%d1
	lsr.w #5,%d1
	bra.s 6f
5:	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
6:	dbra %d1,5b
	moveq #28,%d1
	and.w %d0,%d1
	lsr.w #1,%d1
	neg.w %d1
	jmp 7f(%pc,%d1.w)
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
	move.l %d2,(%a1)+
7:	and.w %d5,%d0
8:	neg.w %d0
	add.w %d0,%d0
	jmp 9f(%pc,%d0.w)
	.rept 11
	move.b %d2,(%a1)+
	.endr
9:	bra.w next
done:	movem.l (%sp)+,%d2-%d7/%a2-%a6
	rts

| to_planes(which tenths of the 240 lines, points, planes): the chip Akiko turns 32 points into 8 planes
	.align 4
to_planes: movem.l %d2-%d3/%a2-%a4,-(%sp)
	move.l 24(%sp),%a0
	move.l 28(%sp),%a2
	move.l 32(%sp),%a1
	lea 0xB80038,%a3
	move.w #239,%d3
line:	move.w (%a0)+,%d0
	bne.s 1f
	lea 320(%a2),%a2
	lea 320(%a1),%a1
	dbra %d3,line
	bra.s 9f
1:	moveq #9,%d2
2:	add.w %d0,%d0
	bcc.s 3f
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a2)+,(%a3)
	move.l (%a3),(%a1)+
	move.l (%a3),36(%a1)
	move.l (%a3),76(%a1)
	move.l (%a3),116(%a1)
	move.l (%a3),156(%a1)
	move.l (%a3),196(%a1)
	move.l (%a3),236(%a1)
	move.l (%a3),276(%a1)
	dbra %d2,2b
	bra.s 4f
3:	lea 32(%a2),%a2
	addq.l #4,%a1
	dbra %d2,2b
4:	lea 280(%a1),%a1
	dbra %d3,line
9:	movem.l (%sp)+,%d2-%d3/%a2-%a4
	rts
