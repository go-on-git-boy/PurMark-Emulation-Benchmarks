| boot.s : the first two sectors of the disk. Loads the packed game, unpacks it into fast memory, switches the system off and starts it
	.long 0x444F5300,0,880
	move.l %a1,%a5			| the request to the disk drive, open already
	move.l #SIZE,%d0
	moveq #2,%d1			| chip memory
	jsr -198(%a6)
	tst.l %d0
	jeq fail
	move.l %d0,%a4
	move.l #TOTAL+16,%d0
	moveq #4,%d1			| fast memory
	jsr -198(%a6)
	tst.l %d0
	jeq fail
	add.l #15,%d0
	and.w #0xFFF0,%d0
	move.l %d0,%a3
	move.l %a5,%a1
	move.w #2,28(%a1)
	move.l #SIZE,36(%a1)
	move.l %a4,40(%a1)
	move.l #1024,44(%a1)
	jsr -456(%a6)
	tst.l %d0
	jne fail
	move.l %a5,%a1
	move.w #9,28(%a1)		| motor off
	clr.l 36(%a1)
	jsr -456(%a6)
	| unpack: a byte with two sizes, letters, how far back (low byte first)
	move.l %a4,%a0
	move.l %a3,%a1
	lea (%a4),%a2
	add.l #PACKED,%a2
next:	moveq #0,%d0
	move.b (%a0)+,%d0
	move.w %d0,%d4
	and.w #15,%d4
	lsr.w #4,%d0
	jbsr more
	jra 2f
1:	move.b (%a0)+,(%a1)+
2:	subq.l #1,%d0
	jpl 1b
	cmp.l %a2,%a0
	jcc done
	moveq #0,%d1
	move.b 1(%a0),%d1
	lsl.w #8,%d1
	move.b (%a0),%d1
	addq.l #2,%a0
	move.l %a1,%a5
	sub.l %d1,%a5
	moveq #0,%d0
	move.w %d4,%d0
	jbsr more
	addq.l #3,%d0
3:	move.b (%a5)+,(%a1)+
	subq.l #1,%d0
	jpl 3b
	jra next
more:	cmp.w #15,%d0
	jne 5f
	moveq #0,%d2
4:	move.b (%a0)+,%d2
	add.l %d2,%d0
	cmp.b #255,%d2
	jeq 4b
5:	rts
	| its addresses: the list stands behind the program
done:	lea (%a3),%a0
	add.l #IMAGE,%a0
	move.l %a3,%d1
6:	move.l (%a0)+,%d0
	jmi 7f
	add.l %d1,(%a3,%d0.l)
	jra 6b
7:	cmp.w #37,20(%a6)
	jcs 8f
	jsr -636(%a6)			| CacheClearU
8:	jsr -120(%a6)			| Disable
	jsr -150(%a6)			| SuperState
	jmp (%a3)
fail:	moveq #-1,%d0
	rts
