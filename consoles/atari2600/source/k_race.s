; k_race.s : draws the road of RACE, the part above it is race_top.s. The cars are other ones in every bank: race_k.inc
	.include "com.inc"
	.include "fixed.sym"
	.include "v_race.inc"
	.reloc
	jmp road
; the road behind: sky, wall of teeth, road, wall, sky. LAST: last row, L: how far the wall reaches in, in cycles
.macro FAR LAST,L
	.local l
l:	HM
	lda pa1-34,y
	sta PF1
	lda pa2-34,y
	sta PF2
	lda c0,y
	sta COLUP0
	lda c1-28,y
	sta COLUP1	; 31
	lda rt,y
	SL (L)-40
	stx COLUPF
	SL 96-2*(L)
	sta COLUPF
	lda (g0),y
	sta GRP0
	HM
	lda (g1),y
	sta GRP1
	SND
	lda rt,y
	SL (L)-37
	stx COLUPF
	SL 96-2*(L)
	sta COLUPF
	dey
	cpy #(LAST)-1
	bne l
.endmacro
road:	ldx #$44
	FAR 51,46
	FAR 44,43
	FAR 34,40
	HM
	stx COLUBK
	lda #0
	sta PF2
	jmp nm
; the road in front: only walls and road
nl:	HM
nm:	lda pb0,y
	sta PF0
	lda pb1,y
	sta PF1
	lda c0,y
	sta COLUP0
	lda rt,y
	sta COLUPF
	stx COLUBK
	lda c1-28,y
	sta COLUP1
	lda (g0),y
	sta GRP0
	HM
	lda (g1),y
	sta GRP1
	SND
	lda nz,y
	sta NUSIZ0
	sta HMP0
	dey
	cpy #27
	bne nl
fl:	HM
	lda pb0,y
	sta PF0
	lda pb1,y
	sta PF1
	lda c0,y
	sta COLUP0
	lda rt,y
	sta COLUPF
	lda (g0),y
	sta GRP0
	HM
	lda #0
	sta GRP1
	SND
	lda nz,y
	sta NUSIZ0
	sta HMP0
	dey
	bpl fl
	jmp kend
PADN=13
	.include "race_k.inc"
	.assert <pa1=0,error,"pa1 has to begin a page"
