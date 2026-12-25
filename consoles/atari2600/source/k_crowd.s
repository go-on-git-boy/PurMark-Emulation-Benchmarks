; k_crowd.s : draws CROWD
	.include "com.inc"
	.include "fixed.sym"
	.include "v_crowd.inc"
	.reloc
	jmp start
; walls and curtains: the wall is the colour behind, changed twice in every line. In x: the red behind the folds
; the microphone, rows 91 to 58
ml:	HM
	lda gz-58,y
	sta GRP0
	lda bz-58,y
	sta ENABL
	asl
	sta ENAM1
	lda c0-30,y
	sta COLUP0	; 29
	lda wall-30,y
	sta COLUBK	; 36
	SL 24
	stx COLUBK	; 63
	HM
	SND
	lda wall-30,y
	SL 7
	sta COLUBK	; 36
	SL 24
	stx COLUBK
	dey
	cpy #57
	bne ml
; the cat below it and the laughter, rows 57 to 30
cl:	HM
	lda g0-30,y
	sta GRP0
	lda (gp),y
	sta GRP1
	lda c0-30,y
	sta COLUP0	; 25
	SL 4
	lda wall-30,y
	sta COLUBK	; 36
	lda c1-30,y
	sta COLUP1
	SL 17
	stx COLUBK	; 63
	HM
	SND
	lda wall-30,y
	SL 7
	sta COLUBK
	SL 24
	stx COLUBK
	dey
	cpy #29
	bne cl
; the small sprites become eyes in the hall, rows 29 and 28
	HM
	lda #$20
	sta COLUBK
	lda #0
	sta GRP0
	sta GRP1
	sta PF0
	sta PF1
	sta ENAM1	; 25
	SL 2
	sta RESP0	; 30
	lda #6
	sta NUSIZ0
	lda #2
	sta NUSIZ1
	lda #$0E
	sta COLUP0
	sta COLUP1
	sta HMCLR	; 51
	SL 8
	sta RESP1	; 62: 96 points further
	HM
	SND
	dey
	HM
	lda #0
	sta COLUBK
	sta CTRLPF
	HM
	SND
	dey
; the hall: heads of cats from behind, rows 27 to 0
hl:	HM
hm:	lda (pc),y
	sta COLUPF
	lda (p0),y
	sta PF0
	lda (p1),y
	sta PF1
	lda (p2),y
	sta PF2
	HM
	lda (ep),y
	sta GRP0
	sta GRP1
	SND
	lda hmt,y
	sta HMP0
	sta HMP1
	dey
	bpl hl
	jmp kend
start:	ldx #$40
	HM
	stx COLUBK
	lda #$A0
	sta PF0
	lda #$A8
	sta PF1
	lda #$44
	sta COLUPF
	lda #5
	sta NUSIZ0
	lda #$25
	sta NUSIZ1
	lda #$31
	sta CTRLPF
	HM
	lda #0
	sta COLUP1
	SND
	dey
	jmp ml
PADN=31
	.include "crowd_k.inc"
