; k_battle.s : draws the middle of BATTLE. battle_t.s has what is above and below
	.include "com.inc"
	.include "fixed.sym"
	.include "v_battle.inc"
	.reloc
	ldx #0
	lda #61
	sta lim
	lda #<g1p
	sta nx
	lda #>g1p
	sta nx+1
; loudspeakers at both sides, between them the kittens, the screens, the band
bl:	HM
	lda pf0-23,y
	sta PF0
	lda pf1-23,y
	sta PF1
	lda (g0),y
	sta GRP0
	lda wl-23,y
	SL 4
	sta COLUBK	; 36
	lda (g1),y
	sta GRP1
	lda cpf-23,y
	sta COLUPF
	SL 9
	stx COLUBK	; 63
	lda c0-24,y
	sta COLUP0
	HM
	lda pf2-23,y
	sta PF2
	SND
	lda wl-23,y
	sta COLUBK	; 36
	lda c1-23,y
	sta COLUP1
	SL 12
	dey
	cpy lim
	stx COLUBK	; 63
	bne bl
	jmp (nx)
; P goes to where the next one is wanted. XA was loaded before the line began
.macro PLACE P
	sta WSYNC
	sta HMOVE
	sec
:	sbc #15
	bcs :-
	tay
	sta RESP0+P
	lda fine-241,y
	sta HMP0+P
.endmacro
.macro GAP XA,ROW
	lda XA
	PLACE 0
	HM
	ldy #ROW
	bit nib
	SND
	sta HMCLR
	stx ENAM0
	stx ENAM1
	lda #2
	sta RESMP0
	lda XA+1
	PLACE 1
	HM
	ldy #ROW-1
	bit nib
	SND
	sta HMCLR
.endmacro
g1p:	GAP xm,61	; the lower kittens: two and two, 32 apart
	stx RESMP0
	lda #2
	sta NUSIZ0
	sta NUSIZ1
	sta RESMP1
	HM
	lda #45
	sta lim
	lda #<g2
	sta nx
	lda #>g2
	sta nx+1
	lda #$F0	; the strings run to the guitar
	sta HMM0
	lda #$10
	sta HMM1
	lda c0+35
	sta COLUP0
	lda c1+35
	sta COLUP1
	lda #2
	sta ENAM0
	sta ENAM1
	dey
	HM
	SND
	stx RESMP1
	dey
	jmp bl
g2:	GAP bx,45	; the band: two and two, 64 apart
	lda #22
	sta lim
	lda #<b_bot
	sta nx
	lda #>b_bot
	sta nx+1
	lda #4
	sta NUSIZ0
	sta NUSIZ1
	lda c0+20
	sta COLUP0
	dey
	jmp bl
	.include "battle_k.inc"
