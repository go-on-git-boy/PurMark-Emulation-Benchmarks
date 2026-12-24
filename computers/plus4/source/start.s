; start.s : Commodore Plus/4: the BASIC line, the interrupt at every picture, the copy to the screen
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __BSS_RUN__, __BSS_SIZE__, __LOW_RUN__
	.export _show, __STARTUP__ : absolute = 1
BITS = $C000
	.segment "START"
	.word $1001
	.word next,10
	.byte $9e,"4112",0
next:	.word 0
	.res 3
go:	sei
	ldx #$ff
	txs
	sta $ff3f		; memory in place of the ROMs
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
	lda #<$b800		; the stack of C
	sta sp
	lda #>$b800
	sta sp+1
	lda #<irq
	sta $fffe
	lda #>irq
	sta $ffff
	jsr _draw_init
	jsr _setup
	lda #2			; an interrupt at line 204
	sta $ff0a
	lda #204
	sta $ff0b
	lda #$ff
	sta $ff09
	cli
	jmp _main_
irq:	pha
	txa
	pha
	tya
	pha
	lda $ff09
	sta $ff09
	cld
	jsr ticking
	pla
	tay
	pla
	tax
	pla
	rti
	.code
_show:	ldx #0
	ldy #0
@c:	.repeat LINES,I
	lda _buf+I*STRIDE,x
	sta BITS+320*(1+I/8)+32+(I .mod 8),y
	.endrep
	tya
	clc
	adc #8
	tay
	inx
	cpx #STRIDE
	beq @r
	jmp @c
@r:	rts
