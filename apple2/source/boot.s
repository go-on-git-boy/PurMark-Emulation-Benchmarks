; boot.s : the first sector of the disc, own work. The ROM of the disc controller loads it to $0800 and jumps to $0801; after each further sector it comes back there
; Needs: the ROM's routine at $Cs5C (reads sector $3D of track $41 to $26) with X = slot * 16
	.org $0800
	.byte 1
	bit first
	bmi go
	dec first		; the first time
	txa
	lsr
	lsr
	lsr
	lsr
	ora #$c0
	sta jump+2
	stx slot
go:	ldy left
	beq done
	dec left
	lda sect			; next sector: 2 on, then the odd ones, then the next track
	clc
	adc #2
	cmp #16
	bne :+
	lda #1
	bne ok
:	cmp #17
	bne ok
	jsr seek
	lda #0
ok:	sta sect
	sta $3d
	lda trk
	sta $41
	lda #0
	sta $26
	ldy to
	sty $27
	iny
	cpy #>(MAIN_END)
	bne :+
	ldy #>LOW
:	sty to
	ldx slot
	clc
jump:	jmp $c65c
done:	ldx slot
	lda $c088,x		; motor off
	jmp MAIN
seek:	inc trk			; one track further: two half steps
	jsr half
half:	lda ph
	pha
	clc
	adc #1
	and #3
	sta ph
	jsr on
	pla			; the last magnet off
	asl
	ora slot
	tax
	lda $c080,x
	lda #60
	bne wait
on:	asl
	ora slot
	tax
	lda $c081,x
	lda #30
wait:	ldy #0			; 1.3 ms each
@w:	dey
	bne @w
	sec
	sbc #1
	bne @w
	rts
first:	.byte 0
slot:	.byte 0
left:	.byte SECTORS
sect:	.byte 0
trk:	.byte 0
ph:	.byte 0
to:	.byte >MAIN
	.res $0900-*,0
