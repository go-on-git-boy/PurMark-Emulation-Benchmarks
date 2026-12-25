; l_crowd.s : the sums of CROWD
	.include "com.inc"
	.include "fixed.sym"
	.include "v_crowd.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	jmp pre
init:	ldx #bz+3	; the mouth of the microphone, empty
	jmp clr3
pre:	ldx #gz+15	; above the microphone
	jsr clr3
	ldx #14
@1:	T
	W
	lda micro,x
	sta gz,x
	lda micro-1,x
	sta gz-1,x
	lda micro-2,x
	sta gz-2,x
	dex
	dex
	dex
	bpl @1
	T
	W
	rts
; 32 bytes from x on
clr3:	lda #4
	sta t0
@1:	T
	W
	lda #0
	.repeat 8
	sta 0,x
	inx
	.endrepeat
	dec t0
	bne @1
	rts
; in t0: the number behind table T of 316 numbers for step/2
.macro half T1,TO
	.local ha,hb
	T
	lda step+1
	lsr
	sta t0
	lda step
	ror
	tax
	W
	lda t0
	bne ha
	lda T1,x
	jmp hb
ha:	lda T1+256,x
hb:	sta TO
.endmacro
; the mouth of the microphone
f1:	T
	lda step+1
	lsr
	sta t0
	lda step
	ror
	tax
	W
	lda t0
	bne @2
	lda mouth,x
	jmp @4
@2:	cpx #44
	bcs @3
	lda mouth+256,x
	jmp @4
@3:	lda #0
@4:	sta lv
	tax
	T
	W
	.repeat 5,I
	.if I=3
	T
	W
	.endif
	lda mg+I*4,x
	sta gz+3+I
	lda mb+I*4,x
	sta bz+3+I
	.endrepeat
	half sway,xs
	half walk,xg
	T
	W
	lda step	; the hall laughs
	and #15
	tax
	lda step+1
	lsr
	lda step
	ror
	cmp #96		; 192 to 234
	bcc @5
	cmp #117
	bcc @6
	ldy step+1
	cpy #2
	bcc @5
	ldy step
	cpy #40		; from 552 on
	bcs @6
@5:	ldx #16
@6:	lda bounce,x
	sta t0
	T
	W
	lda t0
	clc
	adc #<hp0
	sta p0
	lda t0
	adc #<hp1
	sta p1
	lda t0
	adc #<hp2
	sta p2
	lda t0
	adc #<hac
	sta pc
	T
	W
	ldx #<eyn
	lda #>hp0
	sta p0+1
	sta p1+1
	lda #>hp2
	sta p2+1
	sta pc+1
	lda step+1	; the eyes open at step 474
	lsr
	lda step
	ror
	cmp #237
	bcs @7
	ldy step+1
	cpy #2
	bcc @8
@7:	ldx #<eyo
@8:	txa
	clc
	adc t0
	sta ep
	lda #>eyo
	sta ep+1
	T
	W
	lda xs
	clc
	adc lv
	jsr sum
	rts
f2:	jsr barset
	T
	W
	lda #>shp	; which shape of the laughter: a new one every 8 pictures
	sta gp+1
	lda step
	and #8
	beq @1
	lda #28
@1:	clc
	adc #<(shp-30)
	sta gp
	T
	lda xs
	ldx #P0
	jsr posd
	lda xs
	clc
	adc #6
	ldx #BL
	jsr posd
	lda xs
	clc
	adc #10
	ldx #M1
	jsr posd
	lda xg
	ldx #P1
	jsr posd
	W
	sta HMOVE
	T
	W
	sta HMCLR
	rts
	.include "crowd_x.inc"
	.assert *<$F800,error,"too long"
