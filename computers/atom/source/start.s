; start.s : Acorn Atom: the interrupts for the clock and the tone, the copy to the screen
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __MOVED_LOAD__, __MOVED_RUN__, __MOVED_SIZE__, __BSS_RUN__, __SMALL_RUN__ : zeropage, __SMALL_SIZE__
	.export _copy_out, _half, __STARTUP__ : absolute = 1
	.segment "ZEROPAGE"
_half:	.res 2			; steps of a millionth of a second until the loudspeaker turns, 0: silence
src:	.res 2
dst:	.res 2
lines:	.res 1
	.segment "START"
	sei
	cld
	ldx #$ff
	txs
	lda #$7F
	sta $B80E
	lda #0
	tay
	sty _half
	sty _half+1
	lda #<__MOVED_LOAD__	; some tables go to the lower memory; the shifts are made where they were
	sta ptr1
	lda #>__MOVED_LOAD__
	sta ptr1+1
	lda #<__MOVED_RUN__
	sta ptr2
	lda #>__MOVED_RUN__
	sta ptr2+1
	ldx #>(__MOVED_SIZE__+255)
@v:	lda (ptr1),y
	sta (ptr2),y
	iny
	bne @v
	inc ptr1+1
	inc ptr2+1
	dex
	bne @v
	lda #<__BSS_RUN__	; empties the free memory behind them and 9800-9FFF. The rest is written before it is read
	sta ptr1
	lda #>__BSS_RUN__
	sta ptr1+1
	ldy #0
	tya
@z:	sta (ptr1),y
	inc ptr1
	bne @z
	inc ptr1+1
	ldx ptr1+1
	cpx #$0A
	bne @z
	ldx #$98
	stx ptr1+1
	ldx #8
@y:	sta (ptr1),y
	iny
	bne @y
	inc ptr1+1
	dex
	bne @y
	ldx #<__SMALL_SIZE__
@s:	sta <(__SMALL_RUN__-1),x
	dex
	bne @s
	lda #<$0A00		; the stack of C
	sta sp
	lda #>$0A00
	sta sp+1
	lda #<irq
	sta $0204
	lda #>irq
	sta $0205
	jsr _draw_init
	jsr _setup
	lda #$40		; timer 1 of the VIA: every 20000 steps. Timer 2: the tone
	sta $B80B
	lda #<19998
	sta $B804
	lda #>19998
	sta $B805
	lda #$E0
	sta $B80E
	cli
	jmp _main_
irq:	lda $B80D		; the ROM has put A on the stack
	and #$20
	beq clock
	lda _half+1
	beq @off
	lda _half
	sta $B808
	lda _half+1
	sta $B809
	lda $B002
	eor #4
	sta $B002
	pla
	rti
@off:	lda $B808
clock:	bit $B80D
	bvc @no
	lda $B804
	txa
	pha
	tya
	pha
	cld
	cli			; the tone goes on meanwhile
	jsr ticking
	pla
	tay
	pla
	tax
@no:	pla
	rti
	.code
_copy_out: lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #<($8000+10*32+4)
	sta dst
	lda #>($8000+10*32+4)
	sta dst+1
	lda #LINES
	sta lines
@l:	ldy #STRIDE-1
@b:	.repeat 4
	lda (src),y
	sta (dst),y
	dey
	.endrep
	bpl @b
	lda src
	clc
	adc #STRIDE
	sta src
	bcc :+
	inc src+1
	clc
:	lda dst
	adc #32
	sta dst
	bcc :+
	inc dst+1
:	dec lines
	bne @l
	rts
	.assert __MOVED_LOAD__ <= _buf, lderror, "tables under the picture"
