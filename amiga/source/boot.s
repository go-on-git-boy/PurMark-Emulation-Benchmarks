| boot.s : the first two sectors of the disk. Loads the program, switches the system off, puts it at 0x400
	.long 0x444F5300,0,880
	move.l %a1,%a5			| the request to the disk drive, open already
	move.l #SIZE,%d0
	moveq #2,%d1			| chip memory
	jsr -198(%a6)
	tst.l %d0
	jeq fail
	move.l %d0,%a4
	move.l %a5,%a1
	move.w #2,28(%a1)
	move.l #SIZE,36(%a1)
	move.l %a4,40(%a1)
	move.l #1024,44(%a1)
	jsr -456(%a6)
	move.l %a5,%a1
	move.w #9,28(%a1)		| motor off
	clr.l 36(%a1)
	jsr -456(%a6)
	jsr -120(%a6)			| Disable
	jsr -150(%a6)			| SuperState
	move.w #0x2700,%sr
	move.w #0x7FFF,0xDFF09A
	move.w #0x7FFF,0xDFF096
	lea copy(%pc),%a0
	lea 0x200.w,%a1
	moveq #15,%d0
1:	move.w (%a0)+,(%a1)+
	dbra %d0,1b
	move.l %a4,%a0
	lea 0x400.w,%a1
	move.l #SIZE,%d0
	jmp 0x200.w
fail:	moveq #-1,%d0
	rts
copy:	move.l (%a0)+,(%a1)+
	subq.l #4,%d0
	jhi copy
	jmp 0x400.w
