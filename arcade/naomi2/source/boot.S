! boot.S : start program for the Naomi and Atomiswave boards, for emulators that ask for one. It wakes the memory, copies the game from the cartridge and starts it. It shows nothing and has no menu, no test mode and no check of the cartridge
	.section .text.start,"ax"
	.globl _start
_start:	mov.l	c1,r0
	mov.l	c2,r1
	mov.l	r1,@r0
	mov	#16,r2
1:	dt	r2
	bf	1b
	mov.l	c3,r0
	ldc	r0,sr
	mov.l	c4,r15
	mov.l	c5,r0
	jmp	@r0
	nop
	.align 2
c1:	.long 0xFF00001C
c2:	.long 0x0000090D
c3:	.long 0x700000F0
c4:	.long 0x8CFFFF00
c5:	.long boot
