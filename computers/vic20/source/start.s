; start.s : Commodore VIC-20: the BASIC line, the clock, the copy to the screen
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __MOVED_LOAD__, __MOVED_RUN__, __MOVED_SIZE__
	.export _show, __STARTUP__ : absolute = 1
BITS = $1000
EVERY = 22150			; 1108405 / 50, less the two the timer takes itself
	.segment "START"
	.word $1201
	.word next,10
	.byte $9e,"8192",0
next:	.word 0
	.code
go:	sei
	ldx #$ff
	txs
	lda #$7f
	sta $911e
	sta $912e
	lda #0
	tay
	sta ptr1
	ldx #$04		; all memory for data: 0400 to 0FFF and A000 to BFFF
	stx ptr1+1
@z:	sta (ptr1),y
	iny
	bne @z
	inx
	cpx #$10
	bne :+
	ldx #$a0
:	stx ptr1+1
	cpx #$c0
	bne @z
	ldx #0			; some tables came where the picture will be
@m:	lda __MOVED_LOAD__,x
	sta __MOVED_RUN__,x
	lda __MOVED_LOAD__+256,x
	sta __MOVED_RUN__+256,x
	lda __MOVED_LOAD__+512,x
	sta __MOVED_RUN__+512,x
	lda __MOVED_LOAD__+768,x
	sta __MOVED_RUN__+768,x
	lda __MOVED_LOAD__+1024,x
	sta __MOVED_RUN__+1024,x
	lda __MOVED_LOAD__+__MOVED_SIZE__-256,x
	sta __MOVED_RUN__+__MOVED_SIZE__-256,x
	inx
	bne @m
	lda #<$2000		; the stack of C
	sta sp
	lda #>$2000
	sta sp+1
	jsr _draw_init
	jsr _setup
	lda #<irq
	sta $0314
	lda #>irq
	sta $0315
	lda #$40
	sta $912b
	lda #<EVERY
	sta $9124
	lda #>EVERY
	sta $9125
	lda #$c0
	sta $912e
	cli
	jmp _main_
irq:	lda $9124
	cld
	jsr ticking
	pla
	tay
	pla
	tax
	pla
	rti
	.macro half N
	.local c, r
	ldx #0
	ldy #0
c:	.repeat PICT,I
	lda _buf+I*STRIDE+N*10,x
	sta BITS+320*(I/16)+160*N+(I .mod 16),y
	.endrep
	tya
	clc
	adc #16
	tay
	inx
	cpx #10
	beq r
	jmp c
r:
	.endmacro
	.macro low N		; the line of letters below
	.local c
	ldx #0
	ldy #0
c:	.repeat LINES-PICT,I
	lda _buf+(PICT+I)*STRIDE+N*10,x
	sta BITS+320*10+160*N+I,y
	.endrep
	tya
	clc
	adc #16
	tay
	inx
	cpx #10
	bne c
	.endmacro
_show:	half 0
	half 1
	low 0
	low 1
	rts
