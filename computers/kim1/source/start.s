; start.s : beginning, clock and the copy to the screen, KIM-1
	.include "zeropage.inc"
	.import _main_,__BSS_RUN__,__BSS_SIZE__
	.export _poll,_copy_out,_buf,__STARTUP__ : absolute = 1
	.exportzp _tick
	.segment "ZEROPAGE"
_tick:	.res 2
last:	.res 1
part:	.res 1
src:	.res 2
dst:	.res 2
n:	.res 1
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
	cpx #$ed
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
	cpx #$04
	bne @2
	lda #<__BSS_RUN__
	sta ptr1
	lda #>__BSS_RUN__
	sta ptr1+1
	ldy #0
	tya
@3:	sta (ptr1),y
	iny
	bne @3
	inc ptr1+1
	ldx ptr1+1
	cpx #$5f
	bne @3
	lda #<$6000		; the stack of C
	sta sp
	lda #>$6000
	sta sp+1
	lda #$7f		; the lights are off; the timer without its interrupt
	sta $1741
	lda #255
	sta $1707
	sta last
	jsr _main_
; the timer counts down once in 1024 millionths of a second. Sixteen of them make one tick; before it runs out it is wound up again
_poll:	pha
	txa
	pha
	ldx $1706
	lda last
	stx last
	sec
	sbc last		; so many have gone
	clc
	adc part
@1:	cmp #16
	bcc @2
	sbc #16
	inc _tick
	bne @1
	inc _tick+1
	bne @1
@2:	sta part
	cpx #128
	bcs @3
	lda #255
	sta $1707
	sta last
@3:	pla
	tax
	pla
	rts
; every block becomes four by four points. 45 lines of blocks, the program changes its own addresses
_copy_out: lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #<($6000+4*40+4)
	sta dst
	lda #>($6000+4*40+4)
	sta dst+1
	lda #45
	sta n
next:	jsr _poll
	lda dst			; the four lines
	ldx dst+1
	clc
	.repeat 4,I
	sta s1+3*I+1
	stx s1+3*I+2
	sta s2+3*I+1
	stx s2+3*I+2
	adc #40
	bcc :+
	inx
	clc
:
	.endrepeat
	sta dst
	stx dst+1
	ldx #0
L1:	txa
	lsr
	lsr
	tay
	lda (src),y
	sta bits
	lsr
	lsr
	lsr
	lsr
	tay
	lda WIDE1,y
s1:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	lda WIDE2,y
	inx
s2:	sta $6000,x
	sta $6000,x
	sta $6000,x
	sta $6000,x
	inx
	txa
	and #3
	beq :+
	lda bits		; the other four blocks
	and #15
	tay
	lda WIDE1,y
	jmp s1
:	cpx #32
	bne L1
	lda src
	clc
	adc #8
	sta src
	bcc :+
	inc src+1
:	dec n
	beq :+
	jmp next
:	rts
	.rodata
WIDE1:	.byte 0,0,0,0,$0f,$0f,$0f,$0f,$f0,$f0,$f0,$f0,$ff,$ff,$ff,$ff
WIDE2:	.byte 0,$0f,$f0,$ff,0,$0f,$f0,$ff,0,$0f,$f0,$ff,0,$0f,$f0,$ff
