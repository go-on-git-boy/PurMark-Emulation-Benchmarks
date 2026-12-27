; start_gb.s : start of a Game Boy game and the inner loops. 0x0000: program, 0x4000: music or film
	.module start
	.globl _main,_ticks,_music_irq,s__INITIALIZER,l__INITIALIZER,s__INITIALIZED,_g_ptr,_g_to,_g_len
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _DATA
_g_ptr:: .ds 2
_g_to:: .ds 2
_g_len:: .ds 1
	.area _INITIALIZED
	.area _HEAD (ABS)
	.org 0x40
	push af
	push bc
	push de
	push hl
	jp irq
	.org 0x100
	nop
	jp start
	.org 0x150
irq:	ld hl,#_ticks
	inc (hl)
	jr nz,1$
	inc hl
	inc (hl)
1$:	call _music_irq
	pop hl
	pop de
	pop bc
	pop af
	reti
start:	di
	ld sp,#0xDFF0
	ld hl,#0xC000
	ld bc,#0x1FF0
2$:	xor a
	ld (hl+),a
	dec bc
	ld a,b
	or c
	jr nz,2$
	ld bc,#l__INITIALIZER
	ld a,b
	or c
	jr z,4$
	ld hl,#s__INITIALIZER
	ld de,#s__INITIALIZED
3$:	ld a,(hl+)
	ld (de),a
	inc de
	dec bc
	ld a,b
	or c
	jr nz,3$
4$:	call _main
5$:	jr 5$
	.area _CODE
; g_len times 4 bytes from g_ptr to g_to in the picture memory, only while the picture chip lets go of it
_out4::
	ld hl,#_g_to
	ld a,(hl+)
	ld h,(hl)
	ld l,a
	ld a,(_g_ptr)
	ld e,a
	ld a,(_g_ptr+1)
	ld d,a
	ld a,(_g_len)
	ld b,a
6$:	di
7$:	ldh a,(0x41)
	and #2
	jr nz,7$
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	ei
	inc de
	dec b
	jr nz,6$
	ret
; the same, one byte at a time
_out1::
	ld hl,#_g_to
	ld a,(hl+)
	ld h,(hl)
	ld l,a
	ld a,(_g_ptr)
	ld e,a
	ld a,(_g_ptr+1)
	ld d,a
	ld a,(_g_len)
	ld b,a
8$:	di
9$:	ldh a,(0x41)
	and #2
	jr nz,9$
	ld a,(de)
	ld (hl+),a
	ei
	inc de
	dec b
	jr nz,8$
	ret
; the map of the next picture: pieces 2 n place,data until 0; 3: next bank. de: where they are, back in bc
	.globl _con_next_bank,_g_map,_g_tiles,_turn_,_most_
_g_map::
1$:	ld a,(de)
	cp #2
	jr nz,2$
	inc de
	ld a,(de)
	ld b,a
	ld c,a
	inc de
	ld a,(de)
	ld l,a
	inc de
	ld a,(de)
	add a,#0x98
	ld h,a
	inc de
3$:	di
4$:	ldh a,(0x41)
	and #2
	jr nz,4$
	ld a,(de)
	ld (hl+),a
	ei
	inc de
	dec b
	jr nz,3$
	bit 0,c
	jr z,1$
	inc de
	jr 1$
2$:	cp #3
	jr nz,5$
	call _con_next_bank
	ld d,b
	ld e,c
	jr 1$
5$:	inc de
	inc de
	ld b,d
	ld c,e
	ret
; tiles for the next picture: pieces 1 n slot,data until most_ are sent or the 4 comes, which sets turn_
_g_tiles::
1$:	ld a,(de)
	dec a
	jr nz,2$
	inc de
	ld a,(de)
	ld b,a
	ld a,(_most_)
	sub b
	jr nc,4$
	xor a
4$:	ld (_most_),a
	ld a,b
	add a,a
	add a,a
	ld b,a		; times 4 bytes
	inc de
	ld a,(de)
	ld l,a
	inc de
	ld h,#0x08	; 0x8000 + slot*16
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	inc de
6$:	di
7$:	ldh a,(0x41)
	and #2
	jr nz,7$
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	inc de
	ld a,(de)
	ld (hl+),a
	ei
	inc de
	dec b
	jr nz,6$
	ld a,(_most_)
	or a
	jr nz,1$
	ld b,d
	ld c,e
	ret
2$:	cp #2
	jr nz,3$
	call _con_next_bank
	ld d,b
	ld e,c
	jr 1$
3$:	inc de
	inc de
	ld a,#1
	ld (_turn_),a
	ld b,d
	ld c,e
	ret
