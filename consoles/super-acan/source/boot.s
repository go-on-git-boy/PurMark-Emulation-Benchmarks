| boot.s : a start file of our own for the tests, in place of the console's (internal_68k.bin): switches itself off and starts the cartridge
	.text
	.long 0xFCFFF0,0xF80010-0xF80000,0,0
	lea 2f(%pc),%a0
	lea 0xFC0000,%a1
	moveq #15,%d0
1:	move.w (%a0)+,(%a1)+
	dbra %d0,1b
	jmp 0xFC0000
2:	move.w #0x000A,0xE9001C
	move.l 0.w,%sp
	move.l 4.w,%a0
	jmp (%a0)
