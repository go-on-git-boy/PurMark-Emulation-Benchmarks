t_lim=own
t_xe=own+1
; title_t.s : parts of the first page that are always there, and the start of a page of text
t_top:	sta WSYNC
	lda #0
	sta CTRLPF
	sta COLUBK
	sta WSYNC
	SND
	lda #$2C	; the ears of the M
	sta COLUPF
	dey
; the name, rows 94 to 85: left and right half are different
tt_nl:	sta WSYNC
	lda n0-85,y
	sta PF0
	lda n1-85,y
	sta PF1
	lda n2-85,y
	sta PF2		; 21
	SL 8
	lda n3-85,y
	sta PF0		; 36
	lda n4-85,y
	sta PF1
	lda n5-85,y
	sta PF2		; 50
	lda (sp),y
	bvc :+
	lsr
	lsr
	lsr
	lsr
:	sta WSYNC
	sta AUDV0
	lda n0-85,y
	sta PF0
	lda n1-85,y
	sta PF1
	lda n2-85,y
	sta PF2		; 21
	SL 5
	lda n3-85,y
	sta PF0		; 36
	lda n4-85,y
	sta PF1
	lda n5-85,y
	sta PF2		; 50
	lda nc-86,y
	sta COLUPF
	dey
	cpy #84
	bne tt_nl
tt_nle:	sta WSYNC
	lda #0
	sta PF0
	sta PF1
	sta PF2
	lda #$0E
	sta COLUP0
	sta COLUP1
	sta WSYNC
	SND
	dey
	jsr tplace
	lda #71
	sta t_lim
	jmp $F518	; text, in the bank with the sound
t_cat:	sta WSYNC
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	sta VDELP0
	sta VDELP1
	lda #2
	sta NUSIZ0
	sta NUSIZ1
	lda #1
	sta CTRLPF
	lda #$B6
	sta COLUP0
	lda #$0E
	sta COLUP1
	sta HMCLR
	sta WSYNC
	jsr snd
	dey
	lda #60+27
	sta WSYNC
	sta HMOVE
	sec
:	sbc #15
	bcs :-
	tay
	sta RESP1
	lda fine-241,y
	sta HMP1
	sta WSYNC
	sta HMOVE
	ldy #70
	bit nib
	jsr snd
	sta HMCLR
	dey
	lda t_xe
	sta WSYNC
	sta HMOVE
	sec
:	sbc #15
	bcs :-
	tay
	sta RESP0
	lda fine-241,y
	sta HMP0
	sta WSYNC
	sta HMOVE
	ldy #69
	bit nib
	jsr snd
	dey
	ldx #$08
	stx COLUPF
	jmp $F51E
; both small sprites three times, side by side, at 60 to 99. Two double lines
tplace:
	sta WSYNC
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	sta GRP1
	lda #3
	sta NUSIZ0
	lda #1
	sta NUSIZ1
	sta VDELP0
	sta VDELP1
	SL 9
	sta RESP0	; 41
	sta RESP1
	lda #TX0
	sta HMP0
	lda #TX1
	sta HMP1
	sta WSYNC
	sta HMOVE
	jsr snd
	dey
	rts
TX0=$30
TX1=$40
	.include "title_t.inc"
