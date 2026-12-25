; unlz80.s : unpacks what lz.c made. HL = packed data, DE = where to. Uses A, BC and lzd (2 bytes)
unlz:	ld a,#0x80
lzrun:	call lzlen
	ldir
	call lzbit
	jr c,lznew
	call lzlen		; the same distance again
lzcopy:	push hl
	ld hl,(lzd)
	add hl,de
	ldir
	pop hl
	call lzbit
	jr nc,lzrun
lznew:	call lzlen
	inc b
	dec b
	ret nz
	dec c
	push af
	ld a,c
	cpl
	ld b,a
	ld a,(hl)
	inc hl
	cpl
	ld c,a
	ld (lzd),bc
	pop af
	call lzlen
	inc bc
	jr lzcopy
lzlen:	ld bc,#1		; a length to BC
1$:	call lzbit
	ret c
	call lzbit
	rl c
	rl b
	jr 1$
lzbit:	add a,a			; the next bit to carry; the last 1 in A marks its end
	ret nz
	ld a,(hl)
	inc hl
	rla
	ret
