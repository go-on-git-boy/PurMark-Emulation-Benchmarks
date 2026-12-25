; start.s : beginning, sound and the copy to the screen, PEL Orao
	.include "zeropage.inc"
	.import _main_,__BSS_RUN__,__BSS_SIZE__
	.export _poll,_copy_out,_wait,_tone,_buf,__STARTUP__ : absolute = 1
	.exportzp _tick,_half
	.segment "ZEROPAGE"
_tick:	.res 2
_half:	.res 1
src:	.res 2
dst:	.res 2
n:	.res 1
k:	.res 1
bits:	.res 1
	.segment "PICTURE"
_buf:	.res 512
	.segment "START"
	sei
	cld
	ldx #$ff
	txs
	lda #0			; nothing in the memory of the game
	tax
@1:	sta $02,x
	inx
	cpx #$fc
	bne @1
	lda #<_buf
	sta ptr1
	lda #>_buf
	sta ptr1+1
	ldy #0
	tya
@2:	sta (ptr1),y
	iny
	bne @2
	inc ptr1+1
	ldx ptr1+1
	cpx #$60
	bne @2
	lda #<$6000		; the stack of C
	sta sp
	lda #>$6000
	sta sp+1
	jsr _main_
_poll:	rts
_wait:	ldx #3			; one 250th of a second at 1 MHz, with the call
	ldy #20
@1:	dey
	bne @1
	dex
	bne @1
	rts
; a short tone: _half is the length of half a wave in steps of 10 millionths of a second. About a fiftieth of a second
_tone:	lda #0
	sta n
	sta k
@1:	sta $8800
	ldx _half
@2:	nop
	nop
	nop
	dex
	bne @2
	lda n			; so much time is over
	clc
	adc _half
	sta n
	bcc @1
	inc k
	lda k
	cmp #8
	bne @1
	rts
; every block becomes four by four points; the first point of a byte is its lowest bit. 56 lines of blocks, the program changes its own addresses
_copy_out: lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #$60
	ldx #0
	stx k
next:	stx n			; the four lines
	.repeat 4,I
	pha
	txa
	ora #I*32
	sta s1+3*I+1
	sta s2+3*I+1
	sta s3+3*I+1
	sta s4+3*I+1
	pla
	sta s1+3*I+2
	sta s2+3*I+2
	sta s3+3*I+2
	sta s4+3*I+2
	.endrepeat
	ldy k			; k: place in the buffer line
	ldx #0
L1:	lda (src),y
	sta bits
	iny
	sty k
	.macro two
	lda #0
	asl bits
	bcc :+
	lda #$0f
:	asl bits
	bcc :+
	ora #$f0
:
	.endmacro
	two
s1:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	inx
	two
s2:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	inx
	two
s3:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	inx
	two
s4:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	inx
	ldy k
	cpx #32
	beq :+
	jmp L1
:
	tya
	bne :+
	inc src+1
:	lda n
	eor #$80
	tax
	php
	lda s1+2
	plp
	bmi :+
	clc
	adc #1
	cmp #$7c
	beq done
:	jmp next
done:	rts
