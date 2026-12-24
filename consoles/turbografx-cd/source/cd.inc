; cd.inc : talks to the disc drive (a SCSI drive behind the registers from 0x1800 on). Used by the start file and by the loader
; order: 6 bytes in ord_. All of it waits; nothing here is needed while the game plays
.Lphase:	lda 0x1800
	and #0xf8
	rts
.Lput:	pha			; one byte of an order
1:	jsr .Lphase
	cmp #0xd0
	bne 1b
	pla
	sta 0x1801
	lda #0x80
	tsb 0x1802
1:	bit 0x1800
	bvs 1b
	trb 0x1802
	rts
.Lack:	lda 0x1801
	pha
	lda #0x80
	tsb 0x1802
1:	bit 0x1800
	bvs 1b
	trb 0x1802
	pla
	rts
.Lorder:	bit 0x1800		; still busy with something: start the drive anew
	bpl 2f
	jsr .Lreset
2:	lda #0x81
	sta 0x1801
	sta 0x1800
	cly
1:	lda ord_,y
	jsr .Lput
	iny
	cpy #6
	bne 1b
	rts
.Lend:	jsr .Lphase		; the drive's answer: a = 0 is good
	cmp #0xd8
	bne .Lend
	jsr .Lack
	pha
1:	jsr .Lphase
	cmp #0xf8
	bne 1b
	jsr .Lack
1:	bit 0x1800
	bmi 1b
	pla
	rts
.Lreset:	lda #2
	tsb 0x1804
	jsr .Lwait
	lda #2
	trb 0x1804
	jsr .Lwait
	stz 0x1802
	rts
.Lwait:	clx
	cly
1:	dex
	bne 1b
	dey
	bne 1b
	rts
.Lready:	ldx #5			; is a disc in, and has the drive read its list?
1:	stz ord_,x
	dex
	bpl 1b
	jsr .Lorder
	jsr .Lend
	cmp #0
	beq 1f
	jsr .Lwait
	bra .Lready
1:	rts
.Lsector:	jsr .Lphase		; one sector to (to_)
	cmp #0xc8
	beq 1f
	cmp #0xd8
	bne .Lsector
	sec			; an error instead of data
	rts
1:	ldx #8
	cly
2:	lda 0x1808
	sta (mos8(to_)),y
	iny
	bne 2b
	inc mos8(to_+1)
	dex
	bne 2b
	clc
	rts
