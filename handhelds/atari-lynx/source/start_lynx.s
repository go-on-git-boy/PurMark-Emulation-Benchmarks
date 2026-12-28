; start_lynx.s : start, the three interrupts (picture, line, sound) and the stream from the cartridge. Atari Lynx
	.section .zp.bss,"aw",@nobits
	.global tick,pend,pend_adr,snd_r,snd_w,line_,sky_on
tick:	.space 2
pend:	.space 1
pend_adr: .space 2
snd_r:	.space 2		; place in the ring of sound, high byte 0 to 7
snd_w:	.space 2
line_:	.space 1
sky_on:	.space 1
blockn:	.space 1
left_:	.space 2		; bytes left in this block of the cartridge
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
	lda #0x98		; counts, again and again, asks at every line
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
	lda #0x00		; the picture at 0xc000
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
	lda #>ring
	sta snd_r+1
	sta snd_w+1
	jmp main

	.section .text.irq,"ax",@progbits
irq:	pha
	phy
	lda 0xfd81
	sta 0xfd80
	pha
	and #0x08		; timer 3: the next sample
	beq 2f
	lda snd_r
	cmp snd_w
	bne 1f
	lda snd_r+1
	cmp snd_w+1
	beq 2f			; nothing there: hold the last one
1:	lda (snd_r)
	sta 0xfd22		; the four sound channels together: as loud as the chip can
	sta 0xfd2a
	sta 0xfd32
	sta 0xfd3a
	inc snd_r
	bne 2f
	lda snd_r+1
	inc
	and #7
	ora #>ring
	sta snd_r+1
2:	pla
	pha
	and #0x01		; a line: the colour of the sky
	beq 3f
	lda sky_on
	beq 3f
	ldy line_
	cpy #102
	bcs 4f
	lda sky_g,y
	sta 0xfda1
	lda sky_br,y
	sta 0xfdb1
4:	inc line_
3:	pla
	and #0x04		; a new picture
	beq 9f
	lda #0xfd		; three lines before the first one seen
	sta line_
	inc tick
	bne 5f
	inc tick+1
5:	lda sky_on		; the first line's colour at once
	beq 6f
	lda sky_g
	sta 0xfda1
	lda sky_br
	sta 0xfdb1
6:	lda pend
	beq 9f
	lda pend_adr
	sta 0xfd94
	lda pend_adr+1
	sta 0xfd95
	stz pend
9:	ply
	pla
	rti

; u8 get1(void): the next byte of the stream
	.section .text.cart,"ax",@progbits
	.global get1,get,stream_at
get1:	lda left_
	ora left_+1
	bne 1f
	jsr next
1:	lda left_
	bne 2f
	dec left_+1
2:	dec left_
	lda 0xfcb2
	rts

; void get(void* to,u16 n) : rc2/3: to, a,x: n. Fast when the block of the cartridge holds it all
get:	sta __rc4
	stx __rc5
	ora __rc5
	beq 9f
	sec			; left_ - n
	lda left_
	sbc __rc4
	sta __rc7
	lda left_+1
	sbc __rc5
	bcc 5f			; goes over the end of the block: byte by byte
	sta left_+1
	lda __rc7
	sta left_
	ldy #0
	ldx __rc5		; whole pages
	beq 3f
1:	lda 0xfcb2
	sta (__rc2),y
	iny
	bne 1b
	inc __rc3
	dex
	bne 1b
3:	ldx __rc4
	beq 9f
4:	lda 0xfcb2
	sta (__rc2),y
	iny
	dex
	bne 4b
9:	rts
5:	ldy #0
6:	lda __rc4
	bne 7f
	lda __rc5
	beq 9b
	dec __rc5
7:	dec __rc4
	jsr get1
	sta (__rc2),y
	iny
	bne 6b
	inc __rc3
	bra 6b

; void sound(u8 blocks) : blocks of 32 samples into the ring. A block: the number of a table of 16 steps (STEPS), then 16 bytes of two steps each
	.section .text.sound,"ax",@progbits
	.global sound
sound:	sta __rc8		; blocks
	lda snd_w
	sta __rc10
	lda snd_w+1
	sta __rc11
	phx
	phy
1:	lda __rc8
	beq 9f
	dec __rc8
	jsr get1		; the table: STEPS + 16 * n
	asl
	asl
	asl
	asl
	clc
	adc #<STEPS
	sta __rc12
	lda #>STEPS
	adc #0
	sta __rc13
	ldx #16
2:	jsr get1
	sta __rc14
	lsr
	lsr
	lsr
	lsr
	tay
	lda (__rc12),y
	clc
	adc level
	sta level
	sta (__rc10)
	inc __rc10
	lda __rc14
	and #15
	tay
	lda (__rc12),y
	clc
	adc level
	sta level
	sta (__rc10)
	inc __rc10
	bne 3f
	lda __rc11
	inc
	and #7
	ora #>ring
	sta __rc11
3:	dex
	bne 2b
	sei
	lda __rc10
	sta snd_w
	lda __rc11
	sta snd_w+1
	cli
	bra 1b
9:	ply
	plx
	rts
	.section .zp.bss,"aw",@nobits
level:	.space 1
	.section .text.cart,"ax",@progbits
next:	lda #<2048
	sta left_
	lda #>2048
	sta left_+1
	inc blockn
	lda blockn
	bra block

; void stream_at(u8 block) : the stream begins with this block
stream_at:
	sta blockn
	stz left_
	lda #>2048
	sta left_+1
	lda blockn
block:	phx			; eight bits go into the address one by one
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
	plx
	rts
