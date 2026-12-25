; k_title.s : draws the text and the cat of the first page. title_t.s has the name above
	.include "com.inc"
	.include "fixed.sym"
	.include "v_title.inc"
	.include "text.inc"
	.reloc
	jsr txt
	jmp t_cat
cl:	sta WSYNC	; rows 68 to 33: face in the middle, whiskers at both sides, only in the first line
	lda wl-33,y
	sta PF1
	lda fa-33,y
	sta PF2
	lda e0-33,y
	sta GRP0
	lda e1-33,y
	sta GRP1	; 28
	lda fc-33,y
	SL 3
	sta COLUPF	; 38
	lda wr-33,y
	sta PF1
	ldx wc-33,y
	SL 8
	stx COLUPF	; 60
	sta WSYNC
	lda #0
	sta PF1
	SND
	lda fc-33,y
	SL 5
	sta COLUPF	; 38
	SL 19
	ldx #$08
	stx COLUPF	; 62
	dey
	cpy #32
	bne cl
	sta WSYNC
	lda #0
	sta PF2
	lda #$0E
	sta COLUP0
	sta COLUP1
	sta HMCLR
	sta WSYNC
	SND
	dey
	jsr tplace
tn:	tya		; how far the next line goes: 5 rows
	sec
	sbc #5
	sta lim
	bit nib
	jsr txt
	cpy #1
	beq tend
	sta WSYNC	; between two lines another colour
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	lda tc,y
	sta COLUP0
	sta COLUP1
	sta WSYNC
	SND
	dey
	jmp tn
tend:	sta WSYNC
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	sta WSYNC
	SND
	dey
	sta WSYNC
	sta WSYNC
	SND
	jmp kend
txt:	TEXT "tb",2
	rts
	.include "title_k.inc"
