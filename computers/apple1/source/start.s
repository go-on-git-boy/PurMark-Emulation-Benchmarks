; start.s : beginning, clock and the way to the screen, Apple I
	.include "zeropage.inc"
	.import _main_
	.export _poll,_send,_picture,_buf,__STARTUP__ : absolute = 1
	.exportzp _tick,_left,_letter
	.segment "ZEROPAGE"
_tick:	.res 2
_left:	.res 1			; so many letters of the picture still go out
_letter: .res 1
next:	.res 1
src:	.res 2
dst:	.res 1
n:	.res 1
k:	.res 1
c0:	.res 1
c1:	.res 1
	.segment "PICTURE"
_buf:	.res 512
text:	.res 256
	.segment "START"
	sei
	cld
	ldx #$ff
	txs
	lda #0			; nothing in the memory of the game
	tax
@1:	sta $02,x
	inx
	cpx #$f8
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
	cpx #$3f
	bne @2
	lda #<$3f00		; the stack of C
	sta sp
	lda #>$3f00
	sta sp+1
	lda #0			; the chip for keyboard and screen, as the computer's own monitor sets it
	sta $d013
	lda #$7f
	sta $d012
	lda #$a7
	sta $d013
	jsr _main_
; the screen takes one letter with every picture of the television, sixty a second: that is the clock. With nothing to say it gets a sign that it does not show
_poll:	bit $d012
	bmi @9
	pha
	tya
	pha
	lda #0
	ldy _left
	beq @1
	dec _left
	ldy next
	inc next
	lda text,y
@1:	ora #$80
	sta $d012
	inc _tick
	bne @2
	inc _tick+1
@2:	pla
	tay
	pla
@9:	rts
_send:	bit $d012
	bmi _send
	lda _letter
	ora #$80
	sta $d012
	inc _tick
	bne @1
	inc _tick+1
@1:	rts
; 16 by 11 letters after how many of the 16 blocks are on
_picture: lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #0
	sta dst
	lda #11
	sta n
@1:	lda #0
	sta k
@2:	jsr _poll
	lda #0
	sta c0
	sta c1
	ldy k
@3:	lda (src),y
	and #15
	tax
	lda COUNT,x
	clc
	adc c1
	sta c1
	lda (src),y
	lsr
	lsr
	lsr
	lsr
	tax
	lda COUNT,x
	clc
	adc c0
	sta c0
	tya
	clc
	adc #8
	tay
	cpy #32
	bcc @3
	ldy dst
	ldx c0
	lda SHADES,x
	sta text,y
	iny
	ldx c1
	lda SHADES,x
	sta text,y
	iny
	sty dst
	inc k
	lda k
	cmp #8
	bne @2
	lda #13
	sta text,y
	inc dst
	lda src
	clc
	adc #32
	sta src
	bcc @4
	inc src+1
@4:	dec n
	bne @1
	ldy dst
	lda #13			; and an empty line
	sta text,y
	iny
	lda #0
	sta next
	sty _left
	rts
	.rodata
COUNT:	.byte 0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4
SHADES:	.byte " .-:=+*OX%$&8@##M"
