; l_race.s : the sums of RACE
	.include "com.inc"
	.include "fixed.sym"
	.include "v_race.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	jsr clr		; before the first picture: the teeth
	ldx #0
	jmp tee
init:	T
	lda #EYEX+8+OFS
	ldx #M1
	jsr posd
	lda #EYEX+6+OFS
	ldx #BL
	jsr posd
	W
	rts
; the colours of the teeth for this picture
f1:	ldx ph
	inx
	cpx #7
	bcc @1
	ldx #0
@1:	stx ph
	jsr tee
	T
	W
	lda ph
	jsr sum
	rts
tee:	.repeat 53,R
	.if R .mod 9=0
	T
	W
	.endif
	lda teeth+R*7,x
	sta rt+R
	.endrepeat
	rts
f2:	jsr barset
	T
	lda step	; which half of the bank
	and #8
	beq @1
	lda #1
@1:	ora #$F0
	sta g0+1	; the left ones: holes in F0 and F1
	lda #$C0
	sta g0
	W
	lda #$F3
	sta g1+1
	lda step
	and #8
	beq @2
	lda #30
@2:	clc
	adc #$C0-28
	sta g1
	lda step+1	; places are kept for every second picture
	lsr
	lda step
	ror
	tax
	bcs @3
	jmp @3
@3:	T
	lda step+1
	cmp #2
	bcs far
	W
	lda step
	lsr
	lda xlt,x
	bcc @4
	adc xlt+1,x
	ror
@4:	sta xl
	lda step
	lsr
	lda xrt,x
	bcc @5
	adc xrt+1,x
	ror
@5:	sta xr
	jmp both
far:	W
	lda step
	lsr
	lda xlt+256,x
	bcc @4
	adc xlt+257,x
	ror
@4:	sta xl
	lda step
	lsr
	lda xrt+256,x
	bcc @5
	adc xrt+257,x
	ror
@5:	sta xr
both:	T
	W
	lda xl
	jsr sum
	T
	lda #EYEX+OFS
	ldx #P0
	jsr posd
	lda #ARCX+OFS
	ldx #P1
	jsr posd
	W
	sta HMOVE
	T
	W
	sta HMCLR
	rts
	.include "race_x.inc"
	.assert *<$F800,error,"too long"
