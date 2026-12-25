; k_flight.s : draws FLIGHT. The shapes are other ones in every bank: flight_k.inc
	.include "com.inc"
	.include "fixed.sym"
	.include "v_flight.inc"
	.reloc
	.segment "H0"
	.include "flight_a.inc"
	.segment "H1"
	.include "flight_b.inc"
	.code
	jmp start	; the loop below must not lie over the end of a page
; the sky: necks, heads, and at the right the board with the eye, drawn by the colour behind
rl:	HM
	lda (g0),y
	sta GRP0
	lda (g1),y
	sta GRP1	; 19
	lda c1,y
	sta COLUP1
	lda c0,y
	sta COLUP0	; 33
	lda h0,y
	sta HMP0	; 40
	SL 5
	lda gre-34,y
	sta COLUP1	; 53: the heads are over, the other small sprite is the green of the eye
	lda brd-34,y
	sta COLUBK	; 60
	lda skyt-34,y
	sta COLUBK	; 67
	HM
	lda c1,y
	sta COLUP1	; 13
	SND
	lda h1,y
	sta HMP1	; 39
	lda len-34,y
	sta COLUPF	; 43
	SL 2
	lda gre-34,y
	sta COLUP1	; 53
	lda brd-34,y
	sta COLUBK	; 60
	lda skyt-34,y
	sta COLUBK	; 67
	dey
	cpy #33
	bne rl		; 74 with the one after: the last row has no more
; the land with its loudspeakers
	HM
	ldx #0
	stx ENAM0
	stx ENAM1
	stx ENABL
	lda #$46
	sta COLUBK
	jmp fm
fl:	HM
fm:	lda (g0),y
	sta GRP0
	lda pfo,y
	sta PF0
	lda pfa,y
	sta PF1
	lda pfb,y
	sta PF2
	lda (g1),y
	sta GRP1
	lda #0
	sta COLUPF
	HM
	lda c0,y
	sta COLUP0
	lda c1,y
	sta COLUP1
	SND
	lda h0,y
	sta HMP0
	lda h1,y
	sta HMP1
	dey
	bpl fl
	jmp kend
start:
; y=92
	HM
	lda #$60
	sta COLUBK
	ldx #0
	stx PF0
	stx PF1
	stx PF2
	lda #$31
	sta CTRLPF
	stx COLUPF
	lda #2
	sta ENAM0
	sta ENAM1
	sta ENABL
	lda #$60
	sta COLUPF
	sta COLUP0
	sta COLUP1
	HM
	SND
	dey
	jmp rl
	.include "flight_k.inc"
	.assert >rl=>start,error,"sky loop over a page"
