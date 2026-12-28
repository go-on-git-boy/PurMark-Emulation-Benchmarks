; start_ngpc.s : start of a Neo Geo Pocket Color game, the interrupt after each picture, the two inner loops of the film
; and what sdcc wants from its library. tlcs_ngpc.py turns it into the console's own instructions (TLCS-900/H)
	.globl _main
start:	di
	ld xsp,#0x6C00
	ld xix,#0
	ld xiy,#0
	ld xiz,#0x200000
	ld xbc,#0
	ld xde,#0x4000		; the constants into the memory
	ld xhl,#CONST_FROM
	ld bc,#CONST_LEN
	ldir
	ld xhl,#DATA_AT		; the variables are 0
	ld bc,#DATA_LEN
1$:	ld (hl),#0
	inc hl
	dec bc
	ld a,b
	or a,c
	jr nz,1$
	ld xde,#0
	ld hl,#frame
	ld (0x6FCC),hl
	ld hl,#0x20
	ld (0x6FCE),hl
	ld xhl,#0
	ei
	call _main
2$:	jr 2$
; a picture is over
frame:	pushl xwa
	pushl xbc
	pushl xde
	pushl xhl
	pushl xix
	pushl xiy
	pushl xiz
	ld xbc,#0
	ld xde,#0
	ld xhl,#0
	ld xix,#0
	ld xiy,#0
	ld xiz,#0x200000
	ld hl,(_ticks)
	inc hl
	ld (_ticks),hl
	ld hl,(_snd_left)	; the sound's copying machines: keep them going until the recording ends
	ld a,h
	or a,l
	jr z,3$
	dec hl
	ld (_snd_left),hl
	ld a,h
	or a,l
	jr z,4$
	ld wa,#0xFFFF
	ldc 0x20,wa
	ldc 0x24,wa
	jr 3$
4$:	ldb 0x7C,0
	ldb 0x7D,0
	ldb 0xA2,0x80
	ldb 0xA3,0x80
3$:	ldb 0x6F,0x4E		; the guard dog
	popl xiz
	popl xiy
	popl xix
	popl xhl
	popl xde
	popl xbc
	popl xwa
	reti
; the recording from its start: the two converters (0xA2 left, 0xA3 right) are fed a byte by a timer each, without the processor
_snd_start::
	ld xwa,#0x210000
	ldc 0x00,xwa
	ldc 0x04,xwa
	ld xwa,#0xA2
	ldc 0x10,xwa
	ld xwa,#0xA3
	ldc 0x14,xwa
	ld wa,#0xFFFF
	ldc 0x20,wa
	ldc 0x24,wa
	ld a,#8			; bytes, the source goes on, the target stays
	ldc 0x22,a
	ldc 0x26,a
	ldb 0x7C,0x11		; timer 1
	ldb 0x7D,0x13		; timer 3
	ret
; the film (make_ngpc.py tells its words). _fp_hi, _fp_lo: where we are; XHL reads there, its upper half has to be 0 again for the C parts.
; tiles for the next picture until _most_ are sent or the 4 comes, which sets _turn_
	.globl _g_tiles,_turn_,_most_,_fp_lo,_fp_hi,_con_next_bank
_g_tiles::
1$:	call film_word		; DE, XHL behind it
	ld a,d
	srl a			; how many tiles
	jr z,5$
	ld c,a
	ld a,(_most_)
	sub a,c
	jr nc,2$
	xor a,a
2$:	ld (_most_),a
	call copy_tiles
	ld a,(_most_)
	or a,a
	jr nz,1$
	jr 7$
5$:	ld a,e
	cp a,#3
	jr nz,6$
	call next_bank
	jr 1$
6$:	ld a,#1
	ld (_turn_),a
7$:	ld xde,#0
	ret
; the rest of the picture, at the moment of the change: the tiles that had to wait, then the map
	.globl _g_map
_g_map::
1$:	call film_word
	ld a,d
	srl a
	jr z,5$
	ld c,a
	call copy_tiles
	jr 1$
5$:	ld a,e
	cp a,#3
	jr nz,2$
	call next_bank
	jr 1$
2$:	call film_word
	ld a,d
	srl a
	srl a
	srl a			; how many places
	jr z,3$
	ld c,a
	ld b,#0
	ld a,d
	and a,#7
	ld d,a
	sla e
	rl d
	ld a,d
	add a,#0x90
	ld d,a
	call copy_words
	jr 2$
3$:	ld a,e
	cp a,#3
	jr nz,6$
	call next_bank
	jr 2$
6$:	cp a,#9
	jr z,1$
4$:	ld xde,#0
	ret
; the next word of the film into DE
film_word:
	ld wa,(_fp_hi)
	toupper hl,wa
	ld hl,(_fp_lo)
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	ld (_fp_lo),hl
	ld wa,#0
	toupper hl,wa
	ret
next_bank:
	call _con_next_bank
	ret
; C tiles from the film to the places from DE & 511 on
copy_tiles:
	ld b,#0
	sla c
	rl b
	sla c
	rl b
	sla c
	rl b			; 8 words a tile
	ld a,d
	and a,#1
	ld d,a
	sla e
	rl d
	sla e
	rl d
	sla e
	rl d
	sla e
	rl d			; 16 bytes a tile
	ld a,d
	add a,#0xA0
	ld d,a
; BC words from the film to DE
copy_words:
	ld wa,(_fp_hi)
	toupper hl,wa
	ld hl,(_fp_lo)
	ldirw
	ld (_fp_lo),hl
	ld wa,#0
	toupper hl,wa
	ret
__divuint:
	ld wa,hl
	extz xwa
	div xwa,de
	ld de,wa
	ret
__moduint:
	ld wa,hl
	extz xwa
	div xwa,de
	upper de,wa
	ret
__moduchar:
	ld h,#0
	ld de,hl
	ld l,a
	ld wa,hl
	extz xwa
	div xwa,de
	upper de,wa
	ret
__divsint:
	ld wa,hl
	exts xwa
	divs xwa,de
	ld de,wa
	ret
__modsint:
	ld wa,hl
	exts xwa
	divs xwa,de
	upper de,wa
	ret
