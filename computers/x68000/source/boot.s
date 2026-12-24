| boot.s : the first sector of the disk, loaded to 0x2000. Loads the program to 0x10000, a side of a track at a time
	jra 1f
	.org 0x20
1:	lea 0x2000.w,%sp
	lea 0x10000,%a1
	move.l #0x03000001,%d2		| 1024 bytes a sector, track 0, side 0, sector 1
	move.w #TRACKS-1,%d5
2:	move.w #0x9070,%d1
	move.l #8192,%d3
	move.w %d5,-(%sp)
	movem.l %d2/%a1,-(%sp)
	moveq #0x46,%d0			| read, a call of the start ROM
	trap #15
	movem.l (%sp)+,%d2/%a1
	move.w (%sp)+,%d5
	lea 8192(%a1),%a1
	bchg #8,%d2			| other side
	jeq 3f
	add.l #0x10000,%d2		| next track
3:	dbra %d5,2b
	jmp 0x10400
