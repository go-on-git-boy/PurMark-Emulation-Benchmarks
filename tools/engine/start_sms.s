; start_sms.s : start of a Master System game and the inner loops. Bank 0 (0x0000): program. 0x4000: music. 0x8000: film
	.module start
	.globl _main,_ticks,_music_irq,s__INITIALIZER,l__INITIALIZER,s__INITIALIZED
	.globl _g_ptr,_g_len
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _DATA
_g_ptr:: .ds 2
_g_len:: .ds 2
	.area _INITIALIZED
	.area _HEAD (ABS)
	.org 0
	di
	im 1
	jp start
	.org 0x38
	push af
	push bc
	push de
	push hl
	push ix
	push iy
	in a,(0xBF)
	ld hl,(_ticks)
	inc hl
	ld (_ticks),hl
	call _music_irq
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
	.org 0x66
	retn
	.org 0x80
start:	ld sp,#0xDFF0
	ld hl,#0xC000
	ld de,#0xC001
	ld bc,#0x1FEF
	ld (hl),#0
	ldir
	xor a
	ld (0xFFFC),a
	ld (0xFFFD),a
	inc a
	ld (0xFFFE),a
	inc a
	ld (0xFFFF),a
	ld bc,#l__INITIALIZER
	ld a,b
	or c
	jr z,1$
	ld hl,#s__INITIALIZER
	ld de,#s__INITIALIZED
	ldir
1$:	call _main
2$:	jr 2$
	.area _CODE
; g_len bytes (a multiple of 32) from g_ptr to the picture chip, slow enough for the time in which a picture is drawn: 26 cycles a byte
_out32::
	ld hl,(_g_ptr)
	ld de,(_g_len)
	ld c,#0xBE
3$:	ld b,#32
4$:	outi
	jp nz,4$
	ld a,e
	sub #32
	ld e,a
	jr nc,5$
	dec d
5$:	ld a,d
	or e
	jr nz,3$
	ret
; g_len bytes (less than 256), as fast as it goes: only in the pause between two pictures
_outfast::
	ld hl,(_g_ptr)
	ld a,(_g_len)
	ld b,a
	ld c,#0xBE
	otir
	ret
; the map of the next picture: pieces 2 n cell,data until 0; 3: next bank. hl: where they are, back in de
	.globl _con_next_bank,_g_map
_g_map::
	ld c,#0xBF
1$:	ld a,(hl)
	cp #2
	jr nz,2$
	inc hl
	ld b,(hl)	; how many
	inc hl
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	ex de,hl
	add hl,hl
	ld a,h
	or #0x78
	ld h,a
	di
	out (c),l
	out (c),h
	ei
	ex de,hl
	ld a,b
	add a,a
	ld b,a
	dec c
	otir
	inc c
	jr 1$
2$:	cp #3
	jr nz,3$
	call _con_next_bank
	ex de,hl
	ld c,#0xBF
	jr 1$
3$:	inc hl
	inc hl
	ex de,hl
	ret
; tiles for the next picture: pieces 1 n slot,data (n is 8 at most) until most_ are sent or the 4 comes, which sets turn_
	.globl _g_tiles,_turn_,_most_
_g_tiles::
	ld c,#0xBF
1$:	ld a,(hl)
	dec a
	jr nz,2$
	inc hl
	ld a,(hl)
	ld b,a
	ld a,(_most_)
	sub b
	jr nc,4$
	xor a
4$:	ld (_most_),a
	ld a,b
	rrca
	rrca
	rrca
	and #0xE0
	ld b,a		; bytes, 0 is 256
	inc hl
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	ex de,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld a,h
	or #0x40
	ld h,a
	di
	out (c),l
	out (c),h
	ei
	ex de,hl
	dec c
5$:	outi
	jp nz,5$
	inc c
	ld a,(_most_)
	or a
	jr nz,1$
	ex de,hl
	ret
2$:	cp #2
	jr nz,3$
	call _con_next_bank
	ex de,hl
	ld c,#0xBF
	jr 1$
3$:	inc hl
	inc hl
	ld a,#1
	ld (_turn_),a
	ex de,hl
	ret
