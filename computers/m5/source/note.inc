_note::	out (0x20),a
	ret
; a line of the land into rb: fields of the width that dx says, from the middle on. The picture is calculated, because the cartridge is too small for it
_landline::
	ld de,(_dx)
	ld h,d			; hl = 64 * dx * 2 - dx / 2, the other way round
	ld l,e
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	srl d
	rr e
	or a,a
	sbc hl,de
	ex de,hl
	ld hl,#0
	or a,a
	sbc hl,de
	ld de,(_dx)
	exx
	ld hl,#_rb
	ld b,#32
	exx
1$:	ld b,#8
2$:	ld a,h
	rra
	rl c
	add hl,de
	djnz 2$
	ld a,c
	exx
	ld (hl),a
	inc hl
	djnz 3$
	exx
	ret
3$:	exx
	jr 1$
