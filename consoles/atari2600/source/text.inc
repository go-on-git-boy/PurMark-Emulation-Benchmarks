; text.inc : lines of text, 40 points wide, from five tables of bytes. V says which half of the sound byte
; TEXT TAB,ROW : rows from y down to lim+1. TAB: names of the tables, the first byte is row ROW
.macro TBODY TAB,ROW
	lda .ident(.concat(TAB,"0"))-(ROW),y
	sta GRP0
	lda .ident(.concat(TAB,"1"))-(ROW),y
	sta GRP1
	lda .ident(.concat(TAB,"2"))-(ROW),y
	sta GRP0	; 21
	ldx .ident(.concat(TAB,"4"))-(ROW),y
	lda .ident(.concat(TAB,"3"))-(ROW),y
	sta GRP1	; 32
	stx GRP0
	sta GRP1	; 38
.endmacro
.macro TEXT TAB,ROW
	.local a1,a2
a1:	sta WSYNC
	SL 13
	TBODY TAB,ROW
	lda (sp),y
	bvc a2
	lsr
	lsr
	lsr
	lsr
a2:	sta WSYNC
	sta AUDV0
	SL 10
	TBODY TAB,ROW
	dey
	cpy lim
	bne a1
.endmacro
