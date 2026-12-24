; start.S : start of the program, the interrupt, reading the cartridge. Atari Lynx
	.section .zp.bss,"aw",@nobits
	.global tick,shown_,ready,dispat
tick:	.space 2
shown_:	.space 2
ready:	.space 1
dispat:	.space 2
byte_:	.space 1
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0xff
	txs
	lda #0x0c		; memory under the vectors, the chips' registers stay
	sta 0xfff9
	ldx #28			; no timer asks for anything
	lda #0
1:	sta 0xfd01,x
	dex
	dex
	dex
	dex
	bpl 1b
	lda #0x1d
	sta 0xfd8c
	lda #0xff
	sta 0xfd80
	lda #158		; a line: 159 microseconds
	sta 0xfd00
	lda #0x18
	sta 0xfd01
	lda #104		; 105 lines: a picture
	sta 0xfd08
	lda #0x9f
	sta 0xfd09
	lda #0x29
	sta 0xfd93
	lda #0x1a
	sta 0xfd8a
	lda #0x0b
	sta 0xfd8b
	ldx #31
	lda #0
2:	sta 0xfda0,x
	dex
	bpl 2b
	lda #0x38		; the first picture
	sta 0xfd94
	lda #0xc0
	sta 0xfd95
	lda #0x0d
	sta 0xfd92
	lda #<irq
	sta 0xfffe
	lda #>irq
	sta 0xffff
	lda #<__bss_start	; clear the memory
	sta __rc2
	lda #>__bss_start
	sta __rc3
	ldy #0
	tya
3:	sta (__rc2),y
	iny
	bne 3b
	inc __rc3
	ldx __rc3
	cpx #0xc0
	bcc 3b
	ldx #__zbss_size
4:	stz __zbss_start-1,x
	dex
	bne 4b
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	jmp main

; void cart_read(u8 block,void* to,u16 n) : a block has 1024 bytes. a: block, rc2/3: to, x and rc4: n
	.section .text.cart,"ax",@progbits
	.global cart_read
cart_read:
	ldy __rc4
	sty __rc5
	stx __rc4
	jsr block		; blocks begin at their first byte
	ldy #0
	lda #4
	sta byte_
1:	lda __rc4
	bne 2f
	lda __rc5
	bne 2f
	rts
2:	lda 0xfcb2
	sta (__rc2),y
	iny
	bne 3f
	inc __rc3
	dec byte_
	bne 3f
	lda #4
	sta byte_
	inc blockn
	lda blockn
	jsr block
	ldy #0
3:	lda __rc4
	bne 4f
	dec __rc5
4:	dec __rc4
	bra 1b
block:	sta blockn		; eight bits go into the address one by one
	sta __rc6
	ldx #8
	sec
1:	rol __rc6
	lda #0x09		; the bit on the line, then the clock
	bcc 2f
	lda #0x0b
2:	sta 0xfd8b
	lda #3
	sta 0xfd87
	dec
	sta 0xfd87
	dex
	bne 1b
	lda #0x0b
	sta 0xfd8b
	rts
	.section .text.irq,"ax",@progbits
irq:	pha
	phx
	phy
	lda 0xfd81
	sta 0xfd80
	and #4
	beq 9f
	inc tick
	bne 1f
	inc tick+1
1:	lda ready
	beq 3f
	sec
	lda tick
	sbc shown_
	cmp every
	bcc 3f
	lda dispat
	sta 0xfd94
	lda dispat+1
	sta 0xfd95
	lda tick
	sta shown_
	lda tick+1
	sta shown_+1
	stz ready
3:	lda #>9f		; the C part is an interrupt function of its own and ends with rti
	pha
	lda #<9f
	pha
	php
	jmp vblank_c
9:	ply
	plx
	pla
	rti
	.section .bss,"aw",@nobits
blockn:	.space 1
