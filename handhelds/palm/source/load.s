| load.s : the start of resource code 1. Gets memory for the game, copies it there, corrects its addresses and runs it.
| Behind it: length of the program, length with its empty memory, number of addresses, the addresses (words), the program
	.macro CALL n
	trap #15
	.word \n
	.endm
	link %a6,#-12
	movem.l %d3-%d5/%a2-%a4,-(%sp)
	pea -12(%a6)
	pea -8(%a6)
	pea -4(%a6)
	CALL 0xA08F		| SysAppStartup
	lea 12(%sp),%sp
	tst.w %d0
	jne 9f
	move.l -4(%a6),%a0
	tst.w (%a0)		| only when started in the normal way
	jne 8f
	lea info(%pc),%a3
	move.l 4(%a3),-(%sp)
	CALL 0xA013		| MemPtrNew
	addq.l #4,%sp
	move.l %a0,%d3
	jeq 8f
	move.l %a0,%a2
	move.w 8(%a3),%d4	| addresses
	lea 10(%a3),%a4
	move.l %a4,%a1
	moveq #0,%d0
	move.w %d4,%d0
	add.l %d0,%d0
	add.l %d0,%a1		| the program
	move.l (%a3),%d0
	move.l 4(%a3),%d1
	sub.l %d0,%d1
	lsr.l #1,%d0
1:	move.w (%a1)+,(%a0)+
	subq.l #1,%d0
	jne 1b
	lsr.l #1,%d1
2:	clr.w (%a0)+
	subq.l #1,%d1
	jne 2b
	jra 4f
3:	moveq #0,%d0
	move.w (%a4)+,%d0
	add.l %d3,(%a2,%d0.l)
4:	dbra %d4,3b
	jsr (%a2)
	move.l %d3,-(%sp)
	CALL 0xA012		| MemChunkFree
	addq.l #4,%sp
8:	move.l -12(%a6),-(%sp)
	move.l -8(%a6),-(%sp)
	move.l -4(%a6),-(%sp)
	CALL 0xA090		| SysAppExit
	lea 12(%sp),%sp
9:	movem.l (%sp)+,%d3-%d5/%a2-%a4
	unlk %a6
	moveq #0,%d0
	rts
	.even
info:
