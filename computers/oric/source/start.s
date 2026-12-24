; start.s : Oric: the interrupt 50 times a second, the copy to the screen
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __BSS_RUN__, __BSS_SIZE__, __LOW_RUN__
	.export _copy_out, __STARTUP__ : absolute = 1
	.segment "ZEROPAGE"
src:	.res 2
dst:	.res 2
lines:	.res 1
group:	.res 1
t:	.res 1
	.segment "START"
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
	lda #<$A000		; the stack of C
	sta sp
	lda #>$A000
	sta sp+1
	ldx #0			; the tables for the copy
@t:	txa
	lsr
	lsr
	ora #$40
	sta T1,x
	txa
	and #3
	asl
	asl
	asl
	asl
	ora #$40
	sta T2,x
	txa
	lsr
	lsr
	lsr
	lsr
	sta T3,x
	txa
	and #15
	asl
	asl
	ora #$40
	sta T4,x
	txa
	and #$C0
	asl
	rol
	rol
	sta T5,x
	txa
	and #63
	ora #$40
	sta T6,x
	inx
	bne @t
	jsr _draw_init
	jsr _setup
	lda #$4C		; the ROM of the Atmos goes on at 0244 when an interrupt comes, that of the Oric-1 at 0228
	sta $0244
	sta $0228
	lda #<irq
	sta $0245
	sta $0229
	lda #>irq
	sta $0246
	sta $022A
	lda #$7F		; only timer 1 of the VIA, every 20000 steps
	sta $030E
	lda #$40
	sta $030B
	lda #<19998
	sta $0304
	sta $0306
	lda #>19998
	sta $0305
	lda #$C0
	sta $030E
	cli
	jmp _main_
irq:	pha
	txa
	pha
	tya
	pha
	lda $0304
	cld
	jsr ticking
	pla
	tay
	pla
	tax
	pla
	rti
	.segment "BSS"
	.align 256
T1:	.res 256
T2:	.res 256
T3:	.res 256
T4:	.res 256
T5:	.res 256
T6:	.res 256
	.code
; 3 bytes of 8 points make 4 of 6
_copy_out:	lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #<($A000+14*40+2)
	sta dst
	lda #>($A000+14*40+2)
	sta dst+1
	lda #LINES
	sta lines
line_:	ldy #0
	sty to+1
	lda #9
	sta group
grp:	lda (src),y
	tax
	iny
	lda T2,x
	sta t
	lda T1,x
	pha
	lda (src),y
	tax
	iny
	lda T3,x
	ora t
	pha
	lda T4,x
	sta t
	lda (src),y
	tax
	iny
	sty from+1
	lda T5,x
	ora t
	pha
	lda T6,x
to:	ldy #0
	iny
	iny
	iny
	sta (dst),y
	pla
	dey
	sta (dst),y
	pla
	dey
	sta (dst),y
	pla
	dey
	sta (dst),y
	tya
	adc #4			; carry is clear: ROL and ADC never set it here
	sta to+1
from:	ldy #0
	dec group
	bne grp
	lda (src),y		; the last byte of the line
	tax
	ldy #36
	lda T1,x
	sta (dst),y
	iny
	lda T2,x
	sta (dst),y
	lda src
	clc
	adc #STRIDE
	sta src
	bcc :+
	inc src+1
	clc
:	lda dst
	adc #40
	sta dst
	bcc :+
	inc dst+1
	clc
:	dec lines
	beq :+
	jmp line_
:	rts
