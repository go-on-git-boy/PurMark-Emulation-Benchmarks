; l_flight.s : the sums of FLIGHT
	.include "com.inc"
	.include "fixed.sym"
	.include "v_flight.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	jmp clr
init:	T
	lda #104+OFS
	ldx #M0
	jsr posd
	lda #118+OFS
	ldx #M1
	jsr posd
	lda #116+OFS
	ldx #BL
	jsr posd
	W
	rts
; every part of the work begins and ends in the second line of a tick
f1:	rts
f2:	jsr barset
	T
	lda step	; which bank, which picture in it
	and #7
	sta pn
	W
	lda step+1
	sta t0
	lda step
	lsr t0
	ror
	lsr t0
	ror
	lsr t0
	ror
	sta bk
	lda #<SHAPE
	sta g0
	lda #<(SHAPE+92)
	sta g1
	lda pn
	and #4
	beq @1
	lda #<(SHAPE+184)
	sta g0
	lda #<(SHAPE+276)
	sta g1
@1:	T
	ldx #>SHAPE
	stx g0+1
	ldx #>(SHAPE+92)
	stx g1+1
	W
	lda pn
	and #4
	beq @2
	ldx #>(SHAPE+184)
	stx g0+1
	ldx #>(SHAPE+276)
	stx g1+1
@2:	lda #$05
	sta NUSIZ0
	lda #$27
	sta NUSIZ1
	T
	lda step
	W
	jsr sum
	T
	ldx bk
	lda fx0,x
	ldx #P0
	jsr posd	; from first line to first line
	ldx bk
	lda fx1,x
	ldx #P1
	jsr posd
	W
	sta HMOVE
	T
	W
	sta HMCLR
	rts
	.include "flight_x.inc"
	.assert *<$F800,error,"too long"
