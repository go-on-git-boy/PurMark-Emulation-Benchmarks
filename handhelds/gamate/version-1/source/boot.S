; boot.S : a start program of our own for emulators, for those who don't own the console's. It opens the cartridge and jumps into our game; other games don't start with it
	.section .text,"ax",@progbits
	.global boot
boot:	sei
	cld
	ldx #0xff
	txs
	ldy #0
1:	lda word,y		; the lock in a cartridge wants this word, eight bits and one more each
	ldx #9
2:	pha
	and #0x80
	beq 3f
	lda #4
3:	sta 0x6000
	pla
	asl
	dex
	bne 2b
	iny
	cpy #15
	bne 1b
	ldx #8
4:	lda 0x6000
	dex
	bne 4b
	jmp 0x6000
word:	.ascii "BIT CORPORATION"
none:	rti
	.org 0xFFA
	.short none,boot,0x6003
