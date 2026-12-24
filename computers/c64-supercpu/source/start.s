; start.s : C64 with a SuperCPU: beginning, the clock by the interrupt below the picture, and the copy to the picture that is not shown
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __LOW_RUN__
	.export _copy_out, _shown, _hidden, __STARTUP__ : absolute = 1
	.segment "HEAD"
	.word $0801
	.segment "START"
	.word next, 2026	; 2026 SYS 2061
	.byte $9E, "2061", 0
next:	.word 0
	sei
	cld
	ldx #$ff
	txs
	lda #$7F		; no interrupts by the timers
	sta $DC0D
	sta $DD0D
	lda $DC0D
	lda $DD0D
	lda #$35		; memory everywhere except D000 to DFFF
	sta $01
	sta $D07E		; SuperCPU: only what is written to 4000 to 7FFF goes to the slow memory too, quick speed
	sta $D075
	sta $D07F
	sta $D07B
	lda #<__LOW_RUN__	; empty: from LOW to 3FFF
	ldx #>__LOW_RUN__
	ldy #$40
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
	lda sixty		; with 60 pictures every sixth doesn't count
	beq @go
	inc six
	lda six
	cmp #6
	bcc @go
	lda #0
	sta six
	beq @no
@go:	jsr ticking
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
