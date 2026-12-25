; race_top.s : the upper part of RACE. The same in all its banks, so it is always there
rc_xl=own+4	; as in v_race.inc
rc_xr=own+5
rc_top:	HM
	lda #0
	sta COLUBK
	sta PF0
	sta PF1
	sta PF2
	sta COLUPF
	lda #$31
	sta CTRLPF
	lda #$05
	sta NUSIZ0
	lda #$27
	sta NUSIZ1
	lda #$4C
	sta COLUP0
	HM
	SND
	dey
; the sky without anything: every second line black, else it is much too bright
rc_sky:	HM
	lda race_sky-61,y
	sta COLUBK
	HM
	SND
	dey
	cpy #77
	bne rc_sky
; the eye on its board and the finish line
rc_el:	HM
	lda race_sky-61,y
	sta COLUBK
	lda eyb-61,y
	sta GRP0
	lda arc-61,y
	sta GRP1	; 24
	lda een-61,y
	sta ENABL
	sta ENAM1
	lda #$C4
	sta COLUP1	; 39: the green of the eye
	SL 2
	lda arcc-61,y
	sta COLUP1	; 50
	HM
	nop		; as long as lda #, sta
	sta $2D
	SND
	lda #$C4
	sta COLUP1	; 32
	lda eeb-61,y
	sta COLUPF	; 39
	SL 2
	lda arcc-61,y
	sta COLUP1	; 50
	dey
	cpy #60
rc_elx:	bne rc_el
; both small sprites go to the cars
	HM
	ldx #$50
	stx COLUBK
	lda #0
	sta GRP0
	sta GRP1
	sta ENABL
	sta ENAM1
	sta NUSIZ0
	lda #1
	sta CTRLPF
	lda #5
	sta NUSIZ1
	sta NUSIZ0
	HM
	SND
	lda #1
	sta VDELP0
	sta HMCLR
	lda rc_xl
	.repeat 2,I
	sta WSYNC
	sta HMOVE
	stx COLUBK
	sec
:	sbc #15
	bcs :-
	tay
	sta RESP0+I
	lda fine-241,y
	sta HMP0+I
	HM
	ldy #59-I
	bit nib
	SND
	sta HMCLR
	lda rc_xr
	.endrepeat
	dey
	jmp $F518	; the road, in the bank with the sound
	.include "race_t.inc"
	.assert >rc_el=>rc_elx,error,"loop over a page"
