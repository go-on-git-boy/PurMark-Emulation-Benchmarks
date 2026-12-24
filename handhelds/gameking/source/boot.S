; boot.S : a start program of our own for emulators, for those who don't own the console's. It shows the cartridge to the processor and jumps into our game; other games don't start with it
	.section .text,"ax",@progbits
	.global boot
boot:	sei
	cld
	ldx #0xff
	txs
	ldx #15
1:	lda way,x
	sta 0x200,x
	dex
	bpl 1b
	jmp 0x200
way:	lda #1			; the cartridge's first 16 KB at 4000
	sta 0x32
	sta 0x33
	lda #0x81		; and its second 32 KB at 8000
	sta 0x34
	stz 0x35
	jmp 0x4000
none:	rti
	.org 0x3FE0
	.rept 14
	.short none
	.endr
	.short boot,none
