# start.s : beginning of the program in the memory expansion, TI-99/4A
	.section .start,"ax"
	limi 0
	lwpi 0x8300
	li r1,0x8320
	clr r0
1:
	mov r0,*r1+
	ci r1,0x8400
	jne 1b
	li r1,0x2000
2:
	mov r0,*r1+
	ci r1,0x4000
	jne 2b
	li r10,0x3FFE
	li r1,setup_
	li r2,16
3:
	movb *r1+,@>8C02
	dec r2
	jne 3b
	bl @main
4:
	jmp 4b
setup_:	.byte 2,0x80,0xC2,0x81,6,0x82,0xFF,0x83,3,0x84,0x36,0x85,7,0x86,1,0x87
