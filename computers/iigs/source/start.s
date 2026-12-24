; start.s : Apple IIGS: the clock by the interrupt at the end of each picture, and the copy to the screen (as a 65816 with 16 bits)
	.p816
	.smart -
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __BSS_RUN__, __BSS_SIZE__, __LOW_RUN__, popax
	.export _copy_out, _put, __STARTUP__ : absolute = 1
	.segment "START"
	.a8
	.i8
	sei
	ldx #$ff
	txs
	cld
	lda #<__LOW_RUN__
	sta ptr1
	lda #>__LOW_RUN__
	sta ptr1+1
	ldx #>(__BSS_RUN__+__BSS_SIZE__-__LOW_RUN__+255)
	ldy #0
	tya
@z:	sta (ptr1),y
	iny
	bne @z
	inc ptr1+1
	dex
	bne @z
	lda #<$BF00		; the stack of C
	sta sp
	lda #>$BF00
	sta sp+1
	lda $C036		; the quick speed
	ora #$80
	sta $C036
	jsr tables
	jsr _draw_init
	jsr _setup
	lda #0
	sta $C023		; no interrupts by lines and seconds
	lda #$5C		; every interrupt comes past E1/0010
	sta f:$E10010
	lda #<irq
	sta f:$E10011
	lda #>irq
	sta f:$E10012
	lda #0
	sta f:$E10013
	lda #8			; one at the end of each picture
	sta $C041
	sta $C047
	clc			; an empty screen, then on with it
	xce
	rep #$30
	.a16
	.i16
	ldx #$7DFE
	lda #0
@c:	sta f:$E12000,x
	dex
	dex
	bpl @c
	sep #$30
	.a8
	.i8
	sec
	xce
	lda #$C1
	sta $C029
	lda $C034		; a black edge
	and #$F0
	sta $C034
	cli
	jmp _main_
; from the emulation or the native mode, with registers of 8 or 16 bits
irq:	rep #$30
	pha
	phx
	phy
	phd
	phb
	clc
	xce
	php			; C: it was the emulation
	sep #$30
	pea 0
	pld
	pea 0
	plb
	plb
	cld
	lda $C046
	and #8
	beq @no
	sta $C047
	jsr ticking
@no:	plp
	xce
	rep #$30
	plb
	pld
	ply
	plx
	pla
	rti
_put:	pha			; a byte into bank E1
	jsr popax
	sta ptr1
	stx ptr1+1
	lda #$E1
	sta ptr1+2
	pla
	sta [ptr1]
	rts
tables:	clc			; a byte of 8 points becomes four bytes of 2 points, 0 or 15
	xce
	rep #$10
	.i16
	ldx #0
@a:	txa			; the low byte of the place is the number times 2
	rep #$20
	.a16
	txa
	lsr
	sep #$20
	.a8
	xba
	jsr two
	sta f:T1,x
	jsr two
	sta f:T1+1,x
	jsr two
	sta f:T2,x
	jsr two
	sta f:T2+1,x
	inx
	inx
	cpx #512
	bne @a
	sep #$30
	.i8
	sec
	xce
	rts
two:	xba			; the next two points of the byte in B
	asl
	pha
	lda #0
	bcc :+
	lda #$F0
:	sta tmp1
	pla
	asl
	pha
	bcc :+
	lda tmp1
	ora #$0F
	sta tmp1
:	pla
	xba
	lda tmp1
	rts
	.bss
T1:	.res 512
T2:	.res 512
	.code
SCREEN = $2000+14*160+16
_copy_out:	php
	clc
	xce
	phd
	phb
	rep #$30
	.a16
	.i16
	pea $E1E1
	plb
	plb
	ldy #0
	lda #_buf
line_:	tcd
	.repeat 32,K
	lda <K
	and #$00FF
	asl
	tax
	lda f:T1,x
	sta a:SCREEN+K*4,y
	lda f:T2,x
	sta a:SCREEN+K*4+2,y
	.endrepeat
	tya
	clc
	adc #160
	tay
	tdc
	clc
	adc #STRIDE
	cpy #LINES*160
	beq :+
	jmp line_
:	plb
	pld
	sep #$30
	.a8
	.i8
	sec
	xce
	plp
	rts
