| boot.s : the boot blocks of the disk. Loads the program to 0x40000 with the start ROM's own reading call
	.word 0x4C4B			| boot blocks
	bra.w 1f
	.word 0x4418			| run the code in here
	.org 138
1:	lea -80(%sp),%sp
	move.l %sp,%a0
	moveq #19,%d0
	move.l %a0,%a1
2:	clr.l (%a1)+
	dbra %d0,2b
	move.w 0x210.w,22(%a0)		| the drive it starts from
	move.w #-5,24(%a0)		| the driver of the disk drives
	move.l #0x40000,32(%a0)
	move.l #SIZE,36(%a0)
	move.w #1,44(%a0)
	move.l #1024,46(%a0)
	.word 0xA002			| read
	tst.w %d0
	jne 1b
	jmp 0x40000
