; tick6502.s : what happens at every tick: the clock and the music, which is C and wants its own few bytes
	.include "zeropage.inc"
	.export ticking, own_stack
	.import _music
	.importzp _tick
	.segment "SMALL" : absolute
keep:	.res 26
	.res 60
own_stack:
	.code
ticking: inc _tick
	bne :+
	inc _tick+1
:	ldx #25
@a:	lda sp,x
	sta keep,x
	dex
	bpl @a
	lda #<own_stack
	sta sp
	lda #>own_stack
	sta sp+1
	jsr _music
	ldx #25
@b:	lda keep,x
	sta sp,x
	dex
	bpl @b
	rts
