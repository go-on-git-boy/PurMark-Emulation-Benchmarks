; read.inc : reads sectors of a 16-sector disk. DECODE (page with the values of the disk's bytes, made by tables), TWOS (86 bytes), dst, want, field, cnt in page 0
nib:	lda $C0EC
	bpl nib
	rts
; sector WANT of this track to DST
sector:	jsr nib
@a:	cmp #$D5
	bne sector
	jsr nib
	cmp #$AA
	bne @a
	jsr nib
	cmp #$96
	bne @a
	ldy #3			; volume, track, sector, sum: two bytes each
@f:	jsr nib
	sec
	rol
	sta cnt
	jsr nib
	and cnt
	sta field,y
	dey
	bpl @f
	lda field
	eor field+1
	eor field+2
	eor field+3
	bne sector
	lda field+1
	cmp want
	bne sector
@d:	jsr nib
@e:	cmp #$D5
	bne @d
	jsr nib
	cmp #$AA
	bne @e
	jsr nib
	cmp #$AD
	bne sector
	lda #0
	ldy #86
@2:	dey
	sty cnt
@3:	ldy $C0EC
	bpl @3
	eor DECODE,y
	ldy cnt
	sta TWOS,y
	bne @2
@4:	sty cnt
@5:	ldy $C0EC
	bpl @5
	eor DECODE,y
	ldy cnt
	sta (dst),y
	iny
	bne @4
@6:	ldy $C0EC
	bpl @6
	eor DECODE,y
	bne sector
	tay
@7:	ldx #86			; the low two bits of each byte came first
@8:	dex
	bmi @7
	lda (dst),y
	lsr TWOS,x
	rol
	lsr TWOS,x
	rol
	sta (dst),y
	iny
	bne @8
	rts
; the disk's 64 bytes: highest bit set, two ones side by side below it, no more than one pair of noughts
tables:	ldy #0
	ldx #$96
@n:	stx cnt
	txa
	lsr
	ora cnt
	eor #$FF		; a one for each pair of noughts
	and #$7F
	sta want
	dec want
	and want
	bne @no			; more than one pair
	txa
	asl
	and cnt
	and #$7E		; two ones side by side, not counting the highest bit
	beq @no
	tya
	sta DECODE,x
	iny
@no:	inx
	bne @n
	rts
