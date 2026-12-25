; start.s : beginning, clock and the copy to the screen, Microtan 65
	.include "zeropage.inc"
	.import _main_,__BSS_RUN__,__BSS_SIZE__
	.export _poll,_copy_out,_buf,__STARTUP__ : absolute = 1
	.exportzp _tick
	.segment "ZEROPAGE"
_tick:	.res 2
src:	.res 2
dst:	.res 2
l0:	.res 1
l1:	.res 1
l2:	.res 1
l3:	.res 1
n:	.res 1
k:	.res 1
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
	cpx #$5f
	bne @2
	lda #<$5f00		; the stack of C
	sta sp
	lda #>$5f00
	sta sp+1
	lda #$7f		; timer 1 of the first interface chip beats 50 times a second, nobody is interrupted
	sta $bfce
	lda #$40
	sta $bfcb
	lda #<14998
	sta $bfc4
	lda #>14998
	sta $bfc5
	jsr _main_
_poll:	pha
	lda $bfcd
	and #$40
	beq @1
	lda $bfc4
	inc _tick
	bne @1
	inc _tick+1
@1:	pla
	rts
; 64 by 60 blocks, eight of them in every sign
_copy_out: lda $bff0		; from here on signs of blocks
	lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #<$0200
	sta dst
	lda #>$0200
	sta dst+1
	lda #15
	sta n
@1:	jsr _poll
	lda #0
	sta k
@2:	ldy k
	lda (src),y
	sta l0
	tya
	ora #8
	tay
	lda (src),y
	sta l1
	tya
	eor #$18
	tay
	lda (src),y
	sta l2
	tya
	ora #8
	tay
	lda (src),y
	sta l3
	lda k
	asl
	asl
	tay
	jsr four
	inc k
	lda k
	cmp #8
	bne @2
	lda src
	clc
	adc #32
	sta src
	bcc @3
	inc src+1
@3:	lda dst
	clc
	adc #32
	sta dst
	bcc @4
	inc dst+1
@4:	dec n
	bne @1
	rts
	.macro sign
	asl l0
	ror
	asl l0
	ror
	asl l1
	ror
	asl l1
	ror
	asl l2
	ror
	asl l2
	ror
	asl l3
	ror
	asl l3
	ror
	sta (dst),y
	iny
	.endmacro
four:	sign
	sign
	sign
	sign
	rts
