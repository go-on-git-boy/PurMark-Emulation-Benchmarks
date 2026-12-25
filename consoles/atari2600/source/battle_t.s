; battle_t.s : above and below the middle of BATTLE, the same in all its banks
bt_top:	HM		; rows 92 to 83: the night
	lda #0
	sta COLUBK
	sta PF0
	sta PF1
	sta PF2
	lda #4
	sta NUSIZ0
	lda #0
	sta NUSIZ1
	lda #$21
	sta CTRLPF
	lda bt_ct+5
	sta COLUPF
	HM
	jsr snd
	lda bt_u0
	sta COLUP0
	lda bt_u1
	sta COLUP1
	dey
:	HM
	HM
	jsr snd
	dey
	cpy #82
	bne :-
bt_l:	HM		; rows 82 to 77: the frame with its lamps
	lda bt_p0-77,y
	sta PF0
	lda bt_p1-77,y
	sta PF1
	lda bt_p2-77,y
	sta PF2
	lda bt_ct-77,y
	sta COLUPF
	HM
	jsr snd
	dey
	cpy #76
	bne bt_l
	lda #2
	sta ENAM0
	sta ENAM1
	sta ENABL
	jmp $F518
; rows 22 to 0: candles, the front of the stage, the crowd
b_bot:	HM
	lda #$22
	sta COLUBK
	lda #0
	sta GRP0
	sta GRP1
	sta PF0
	sta PF1
	sta PF2
	sta ENABL
	sta RESP0
	sta CTRLPF
	lda #6
	sta NUSIZ0
	lda #2
	sta NUSIZ1
	SL 15
	sta RESP1
	HM
	jsr snd
	lda bt_cc+5
	sta COLUP0
	sta COLUP1
	dey
bt_c:	HM
	lda bt_cb-10,y
	sta COLUBK
	lda bt_cg-10,y
	sta GRP0
	sta GRP1
	lda bt_cc-10,y
	sta COLUP0
	sta COLUP1
	HM
	jsr snd
	dey
	cpy #9
	bne bt_c
	lda step
	and #31
	tax
	lda bt_bo,x
	tax
bt_h:	HM
	lda bt_hc,x
	sta COLUPF
	lda bt_h0,x
	sta PF0
	lda bt_h1,x
	sta PF1
	lda bt_h2,x
	sta PF2
	lda #0
	sta COLUBK
	HM
	jsr snd
	dex
	dey
	bpl bt_h
	jmp kend
	.include "battle_t.inc"
