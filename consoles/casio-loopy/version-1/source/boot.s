! boot.s : a start program of our own for emulators, for those who don't own the console's. It only jumps into the cartridge; other games don't start with it
	.text
	.long boot,0x09080000,boot,0x09080000
	.rept 60
	.long none
	.endr
boot:	mov.l 1f,r0
	mov.l @r0,r0
	jmp @r0
	nop
none:	rte
	nop
	.balign 4
1:	.long 0x0E000000
