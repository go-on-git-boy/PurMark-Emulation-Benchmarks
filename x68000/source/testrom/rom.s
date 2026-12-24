| rom.s : an own start ROM, only good for starting a disk in an emulator: reads the first sector and offers the call that reads sectors
	.org 0
trap15:	cmp.b #0x46,%d0
	jne 9f
	movem.l %d1-%d7/%a0-%a2,-(%sp)
	lea 0xE94001,%a0
	lea 0xE94003,%a2
2:	move.l %d3,%d6			| a sector at a time
	moveq #7,%d7
	bsr cmd2
	moveq #0,%d0
	jra 5f
cmd2:	moveq #0x0F,%d0		| seek
	bsr put
	moveq #0,%d0
	bsr put
	move.l %d2,%d0
	swap %d0
	bsr put
4:	moveq #8,%d0			| is it there
	bsr put
	bsr get
	move.b %d0,%d4
	move.b %d4,0x1000.w
	btst #7,%d4
	jne 4b
	bsr some
	move.b (%a2),%d0
	btst #5,%d4
	jeq 4b
	moveq #0x46,%d0
	bsr put
	move.l %d2,%d0
	lsr.l #6,%d0
	and.b #4,%d0			| side
	bsr put
	move.l %d2,%d0			| track
	swap %d0
	bsr put
	move.l %d2,%d0
	lsr.w #8,%d0
	bsr put
	move.b %d2,%d0
	bsr put
	moveq #3,%d0
	bsr put
	move.b %d2,%d0
	bsr put
	moveq #0x35,%d0
	bsr put
	moveq #-1,%d0
	bsr put
	move.w #1023,%d5
3:	move.b (%a0),%d0
	and.b #0xE0,%d0
	cmp.b #0xC0,%d0
	jne 3b
	move.b (%a2),(%a1)+
	dbra %d5,3b
	rts
5:	addq.b #1,%d2
	sub.l #1024,%d6
	jle 6f
	bsr stop
	bsr cmd2
	jra 5b
6:	bsr stop
	movem.l (%sp)+,%d1-%d7/%a0-%a2
	moveq #0,%d0
9:	rte
stop:	moveq #6,%d5
1:	bsr get
	dbra %d5,1b
	rts
some:	nop
	nop
	rts
get:	move.b (%a0),%d0
	and.b #0xC0,%d0
	cmp.b #0xC0,%d0
	jne get
	move.b (%a2),%d0
	rts
put:	move.w %d0,-(%sp)
1:	move.b (%a0),%d0
	and.b #0xC0,%d0
	cmp.b #0x80,%d0
	jne 1b
	move.w (%sp)+,%d0
	move.b %d0,(%a2)
	rts
start:	lea 0x2000.w,%sp
	move.w #0x2700,%sr
	lea 0.w,%a0			| the vectors
	lea nothing(%pc),%a1
	move.w #255,%d0
1:	move.l %a1,(%a0)+
	dbra %d0,1b
	lea trap15(%pc),%a1
	move.l %a1,0xBC.w
	move.b #0x80,0xE94007		| motor of the first drive
	move.l #300000,%d0
1:	subq.l #1,%d0
	jne 1b
	lea 0x2000.w,%a1
	move.l #0x03000001,%d2
	move.l #1024,%d3
	moveq #0x46,%d0
	trap #15
	jmp 0x2000.w
nothing: rte
	.org 0x10000
	.long 0x2000,0xFE0000+(start-trap15)
	.org 0x20000
