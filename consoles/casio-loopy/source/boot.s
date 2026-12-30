! boot.s : a start program of our own for emulators, for those who don't own the console's. It only jumps into the cartridge (to 480, or for version 1 to the address in its first word); the console's other games don't start with it
	.text
	.long boot,0x09080000,boot,0x09080000
	.rept 60
	.long none
	.endr
boot:	mov.l 1f,r1
	mov.l @r1,r0
	mov.l 2f,r2
	cmp/eq r2,r0
	bf 3f
	mov.l 4f,r0
3:	jmp @r0
	nop
none:	rte
	nop
	.balign 4
1:	.long 0x0E000000
2:	.long 0x0E000080
4:	.long 0x0E000480
