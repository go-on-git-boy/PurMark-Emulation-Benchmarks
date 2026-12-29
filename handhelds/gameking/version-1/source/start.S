; start.S : start of the program, the clock and the sound, the loops that need to be fast. GameKing (65C02 with banks of memory)
	.section .zp.bss,"aw",@nobits
	.global tick,inc0,inc1,inc2,vol0,vol1,vol2,noi
tick:	.space 2
inc0:	.space 2
inc1:	.space 2
inc2:	.space 2
ph0:	.space 2
ph1:	.space 2
ph2:	.space 2
vol0:	.space 1
vol1:	.space 1
vol2:	.space 1
noi:	.space 1
rnd_:	.space 2
sum:	.space 1
left:	.space 1
p1:	.space 2
p2:	.space 2
n_:	.space 1
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0xff
	txs
	lda #0
	tax
	ldx #0x80		; 80 to FF, the rest are the console's registers
1:	sta 0,x
	inx
	bne 1b
	sta p1
	lda #2
	sta p1+1
	ldy #0
2:	lda #0
3:	sta (p1),y
	iny
	bne 3b
	inc p1+1
	lda p1+1
	cmp #0x25
	bne 2b
	lda #0
	sta __rc0
	lda #0x20
	sta __rc1
	inc rnd_
	lda #100
	sta left
	stz 0x40		; the picture lies at 2000 or 2200
	lda #0x20
	sta 0x41
	lda #0x18		; 6000 times a second: 1000 steps of the 6 MHz clock
	sta 0x12
	lda #0x0C
	sta 0x13
	lda #0x44
	sta 0x16
	lda #0xff
	sta 0x17
	lda #2
	sta 0x3E
	stz 0x3F
	cli
	jmp main
.macro voice ph,in,vol
	clc
	lda \ph
	adc \in
	sta \ph
	lda \ph+1
	adc \in+1
	sta \ph+1
	bpl 9f
	clc
	lda sum
	adc \vol
	sta sum
9:
.endm
irq:	pha
	stz sum
	voice ph0,inc0,vol0
	voice ph1,inc1,vol1
	voice ph2,inc2,vol2
	lda noi
	beq 2f
	lsr rnd_+1
	ror rnd_
	bcc 2f
	lda rnd_+1
	eor #0xb4
	sta rnd_+1
	clc
	lda sum
	adc noi
	sta sum
2:	lda sum
	asl
	sta 0x14
	dec left
	beq 1f
	pla
	rti
; every hundredth time, 60 times a second: the tune. The sound goes on meanwhile
1:	lda #100
	sta left
	inc tick
	bne 3f
	inc tick+1
3:	phx
	phy
	lda #>9f
	pha
	lda #<9f
	pha
	php
	cli
	jmp vblank_c		; ends with rti
9:	ply
	plx
	pla
none:	rti
	.section .text.loops,"ax",@progbits
	.global pack,mul8a
; void pack(u8* to,const u8* from) : 32 lines of 48 points, four in a byte; the console has its lowest line first
pack:	clc
	lda __rc2
	adc #<372
	sta p1
	lda __rc3
	adc #>372
	sta p1+1
	lda __rc4
	sta p2
	lda __rc5
	sta p2+1
	lda #32
	sta n_
1:	ldy #0
	ldx #0
2:	lda (p2),y
	.rept 3
	iny
	asl
	asl
	ora (p2),y
	.endr
	iny
	phy
	phx
	ply
	sta (p1),y
	ply
	inx
	cpx #12
	bne 2b
	clc
	lda p2
	adc #48
	sta p2
	bcc 3f
	inc p2+1
3:	sec
	lda p1
	sbc #12
	sta p1
	bcs 4f
	dec p1+1
4:	dec n_
	bne 1b
	rts
; u16 mul8a(u8 a,u8 b) : a product is the difference of two quarter squares. a, x; answer in a, x
mul8a:	stx p1
	sta p2
	sec
	sbc p1
	bcs 1f
	eor #0xff
	inc a
1:	tay			; the difference
	clc
	lda p2
	adc p1
	tax
	bcs 2f
	lda squares,x
	sec
	sbc squares,y
	pha
	lda squares+512,x
	sbc squares+512,y
	tax
	pla
	rts
2:	lda squares+256,x
	sec
	sbc squares,y
	pha
	lda squares+768,x
	sbc squares+512,y
	tax
	pla
	rts
	.section .vec,"ax",@progbits
	.short none,none,none,none,none,none,none,none,none,none,none,irq,none,none,_start,none
