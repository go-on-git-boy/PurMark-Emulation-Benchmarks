; l_battle.s : the sums of BATTLE
	.include "com.inc"
	.include "fixed.sym"
	.include "v_battle.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	jmp pre
; from the tables: half way between two of their numbers in every second picture
.macro half T1,TO
	.local ha,hb,hc
	T
	lda step+1
	lsr
	lda step
	ror
	tax
	W
	lda step+1
	lsr
	bne ha
	lda step
	lsr
	lda T1,x
	bcc hb
	adc T1+1,x
	ror
	jmp hb
ha:	lda step
	lsr
	lda T1+256,x
	bcc hb
	adc T1+257,x
	ror
hb:	sta TO
.endmacro
pre:	ldx #48
@1:	T		; the colours between the loudspeakers
	W
	.repeat 6,I
	lda wls+I,x
	sta wl+I,x
	.endrepeat
	txa
	sec
	sbc #6
	tax
	bpl @1
	T
	W
	lda #67
	sta bx
	lda #80
	sta bx+1
	rts
init:	half xu0,xu
	half xu1,xu+1
	T
	lda #79+OFS
	ldx #BL
	jsr posd
	W
	rts
; the fire: another one every second picture
f1:	lda step
	and #1
	beq :+
	jmp fdone
:
	jsr rnd
	and #7
	tax
	T
	W
	.repeat 12,I
	lda fire+I*3,x
	sta wl+7+I
	.if I=5
	T
	W
	.endif
	.endrepeat
fdone:	half xu0,xu
	half xu1,xu+1
	T
	W
	lda wl+12
	clc
	adc xm
	jsr sum
	rts
f2:	jsr barset
	half xm0,xm
	half xm1,xm+1
	T
	W
	lda #$C0-23
	sta g0
	sta g1
	lda step	; two drawings in a bank
	and #8
	beq @1
	lda #1
@1:	ora #$F0
	sta g0+1
	clc
	adc #2
	sta g1+1
	T
	lda xu
	ldx #P0
	jsr posd
	lda xu+1
	ldx #P1
	jsr posd
	W
	sta HMOVE
	T
	W
	sta HMCLR
	lda #2
	sta RESMP0
	sta RESMP1
	T
	W
	lda #0
	sta RESMP0
	sta RESMP1
	rts
	.include "battle_x.inc"
	.assert *<$F800,error,"too long"
