; start.s : beginning, clock and the copy to the screen, Ohio Scientific Challenger 1P
	.include "zeropage.inc"
	.import _main_,__BSS_RUN__,__BSS_SIZE__
	.export _poll,_copy_out,_buf,__STARTUP__ : absolute = 1
	.exportzp _tick
	.segment "ZEROPAGE"
_tick:	.res 2
src:	.res 2
dst:	.res 2
up:	.res 1
low:	.res 1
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
	cpx #$4f
	bne @2
	lda #<$4f00		; the stack of C
	sta sp
	lda #>$4f00
	sta sp+1
	lda #3			; the serial line: 300 bits a second, ten for a letter
	sta $f000
	lda #$09
	sta $f000
	jsr _main_
; thirty letters a second go out on the serial line: that is the clock. The chip keeps one in advance, so it is enough to look in time
_poll:	pha
	lda $f000
	and #2
	beq @1
	sta $f001
	inc _tick
	bne @1
	inc _tick+1
@1:	pla
	rts
; 64 by 56 blocks, four of them in every sign. Three blocks together are shown as four, the computer has no signs for them
_copy_out: lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #<$d020
	sta dst
	lda #>$d020
	sta dst+1
	lda #28
	sta n
@1:	jsr _poll
	lda #0
	sta k
@2:	ldy k
	lda (src),y
	sta up
	tya
	ora #8
	tay
	lda (src),y
	sta low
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
	adc #16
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
	lda #0
	asl up
	rol
	asl up
	rol
	asl low
	rol
	asl low
	rol
	tax
	lda SIGNS,x
	sta (dst),y
	iny
	.endmacro
four:	sign
	sign
	sign
	sign
	rts
	.rodata
SIGNS:	.byte $20,$a5,$a7,$9a,$a6,$9d,$aa,$a1,$a8,$a9,$9c,$a1,$9b,$a1,$a1,$a1	; bits: above left, above right, below left, below right
