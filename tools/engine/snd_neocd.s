; snd_neocd.s : the program of the sound processor. The music is the recording, played by the YM2610's sample player (ADPCM-A, 18.5 kHz) in five pieces: the title and one for each scene.
; The 68000 sends 0x81 to 0x85 for a piece, 0x86 for quiet. pieces.s (from make_neocd.py) says where they are
	.area _CODE
	di
	ld sp,#0xfffc
	jp go
	.ds 0x38-7
	ei
	reti
	.ds 0x66-0x3b
	push af
	in a,(0)
	ld (0xf800),a
	out (0),a
	pop af
	retn
; register d, value e, of the sample player
adp:	ld a,d
	out (6),a
	call wait
	ld a,e
	out (7),a
	call wait
	ret
wait:	ld b,#8
1$:	djnz 1$
	ret
go:	im 1
	xor a
	ld (0xf800),a
	ld a,#7
	out (4),a
	call wait
	ld a,#0x3f
	out (5),a
	call wait
	ld de,#0x00bf
	call adp
	out (8),a
loop:	ld a,(0xf800)
	or a
	jr z,loop
	ld c,a
	xor a
	ld (0xf800),a
	ld de,#0x00bf
	call adp
	ld a,c
	sub #0x81
	jr c,loop
	cp #5
	jr nc,loop
	add a,a
	add a,a
	ld l,a
	ld h,#0
	ld bc,#_pieces
	add hl,bc
; the same piece on three voices at once, in step: louder than one voice can be
	ld d,#0x10
	call three
	inc hl
	ld d,#0x18
	call three
	inc hl
	ld d,#0x20
	call three
	inc hl
	ld d,#0x28
	call three
	ld de,#0x013f
	call adp
	ld de,#0x08df
	call adp
	ld de,#0x09df
	call adp
	ld de,#0x0adf
	call adp
	ld de,#0x0007
	call adp
	jr loop
three:	ld e,(hl)
	call adp
	inc d
	call adp
	inc d
	call adp
	ret
