; k_results.s : draws the last page: text in an open mouth
	.include "com.inc"
	.include "fixed.sym"
	.include "v_results.inc"
	.include "text.inc"
	.reloc
	sta WSYNC
	lda #0
	sta COLUBK
	lda #1
	sta CTRLPF
	jmp mf
.macro TEETH TB,ROW	; one double line of teeth
	lda .ident(.concat(TB,"0"))-(ROW),y
	sta PF0
	lda .ident(.concat(TB,"1"))-(ROW),y
	sta PF1
	lda .ident(.concat(TB,"2"))-(ROW),y
	sta PF2
	lda .ident(.concat(TB,"3"))-(ROW),y
	sta COLUPF
	sta WSYNC
	jsr snd
	dey
.endmacro
mu:	sta WSYNC	; the upper teeth, rows 95 to 86
mf:	TEETH "mh",86
	cpy #85
	bne mu
	sta WSYNC
	lda #$F0
	sta PF0
	lda #0
	sta PF2
	lda #$C0
	sta PF1
	lda #0
	sta COLUPF
	lda #$1C
	sta COLUP0
	sta COLUP1
	sta WSYNC
	jsr snd
	dey		; 84
	jsr tplace	; and 83 is the first row of text
	lda #11
	sta li
rl:	tya
	sec
	sbc #5
	sta lim
	bit nib
	cpy #30
	bcs st
	cpy #19
	bcc st
	TEXT "rm",19
	jmp gp
st:	TEXT "tb",13
gp:	cpy #12
	beq bot
	sta WSYNC	; between two lines: new colours
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	ldx li
	lda cp,x
	sta COLUPF
	lda ct,x
	bne :+
	lda okc
:	sta COLUP0
	sta COLUP1
	sta WSYNC
	jsr snd
	dec li
	dey
	jmp rl
bot:	sta WSYNC
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	sta WSYNC
	jsr snd
	dey
mb:	sta WSYNC	; the lower ones, rows 11 to 0
	TEETH "ml",0
	bpl mb
	jmp kend
	.include "results_k.inc"
