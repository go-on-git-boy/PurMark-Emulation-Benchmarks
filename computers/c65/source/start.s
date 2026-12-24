; start.s : Commodore 65: beginning, the clock by the interrupt below the picture, and the copy to the picture that is not shown
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __LOW_RUN__
	.export _copy_out, _shown, _hidden, __STARTUP__ : absolute = 1
	.segment "HEAD"
	.word $2001
	.segment "START"
	.word next, 2026	; 2026 SYS 8205
	.byte $9E, "8205", 0
next:	.word 0
	sei
	cld
	lda #$7F		; no interrupts by the timers
	sta $DC0D
	sta $DD0D
	lda $DC0D
	lda $DD0D
	lda #$A5		; the registers of the VIC-III
	sta $D02F
	lda #$96
	sta $D02F
	lda #$35		; memory everywhere except D000 to DFFF
	sta $01
	lda #$04		; none of the system's program, own colours
	sta $D030
	lda #$40		; quick speed
	sta $D031
	lda #0			; A000 to BFFF and E000 to FFFF are 1A000 and 1E000
	tax
	tay
	.byte $A3, $A1		; ldz #
	.byte $5C, $EA		; map, eom
	.byte $A3, 0
	.byte $5B		; tab: the zero page is 0
	.byte $A0, 1, $2B	; ldy #1, tys: the stack is in 0100 ..
	.byte $03		; see: .. and stays there
	ldx #$FF
	txs
	lda #<(CODE_FROM+$4B00)	; the program lies behind the pictures of the VIC: from 4000 on to 8000, the end first
	sta $FB
	sta $FD
	lda #>(CODE_FROM+$4B00)
	sta $FC
	clc
	adc #$40
	sta $FE
	ldx #$4C
	ldy #0
@m:	lda ($FB),y
	sta ($FD),y
	iny
	bne @m
	dec $FC
	dec $FE
	dex
	bne @m
	jmp on
CODE_FROM = $4000
	.code
on:	lda #<__LOW_RUN__	; empty: from LOW to 1FFF
	ldx #>__LOW_RUN__
	ldy #$20
	jsr wipe
	lda #0
	ldx #$E0
	ldy #$FF
	jsr wipe
	lda #0
	ldx #$40
	ldy #$80
	jsr wipe
	lda #<$CFF0		; the stack of C
	sta sp
	lda #>$CFF0
	sta sp+1
	lda #<irq
	sta $FFFE
	lda #>irq
	sta $FFFF
	lda #<nmi
	sta $FFFA
	lda #>nmi
	sta $FFFB
	jsr _draw_init
	jsr _setup
	lda #0
	sta $D015
	sta $D020
	sta $D021
	sta six
	sta _hidden
	lda $DD00
	and #$FC
	ora #2			; the VIC sees 4000 to 7FFF
	sta $DD00
	lda $DD02
	ora #3
	sta $DD02
	lda #$C8
	sta $D016
	lda #$F8
	sta _shown
	sta $D018
	ldx #0			; how far do the lines behind 256 go? 6 with 60 pictures a second
@a:	bit $D011
	bpl @a
@b:	lda $D012
	bit $D011
	bpl @c
	tax
	jmp @b
@c:	cpx #20
	lda #0
	bcs :+
	lda #1
:	sta sixty
	lda #251
	sta $D012
	lda #$3F		; picture of points, 7 lines down, line 251
	sta $D011
	lda #1
	sta $D01A
	sta $D019
	cli
	jmp _main_
wipe:	sta ptr1
	stx ptr1+1
	sty tmp1
	ldy #0
	tya
@z:	sta (ptr1),y
	iny
	bne @z
	inc ptr1+1
	ldx ptr1+1
	cpx tmp1
	bne @z
	rts
irq:	pha
	txa
	pha
	tya
	pha
	cld
	lda #1
	sta $D019
	lda _shown
	sta $D018
	jsr ticking
	lda sixty		; with 50 pictures every fifth counts twice
	bne @no
	inc six
	lda six
	cmp #5
	bcc @no
	lda #0
	sta six
	jsr ticking
@no:	pla
	tay
	pla
	tax
	pla
nmi:	rti
	.segment "SMALL" : absolute
_shown:	.res 1
_hidden: .res 1
sixty:	.res 1
six:	.res 1
	.code
; 32 bytes of 172 lines; the VIC wants them in small columns of 8
.macro COPY to
	ldx #0
	ldy #0
:	.repeat LINES,L
	lda _buf+L*STRIDE,x
	sta to+(L/8)*320+32+(L & 7),y
	.endrepeat
	tya
	clc
	adc #8
	tay
	inx
	cpx #STRIDE
	beq :+
	jmp :-
:	rts
.endmacro
_copy_out: lda _hidden
	beq one
	jmp two
one:	COPY $4000
two:	COPY $6000
