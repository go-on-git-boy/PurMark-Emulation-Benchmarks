; start.s : beginning, clock, tone and the copy to the screen, Jupiter Ace
	.module start
	.globl _main_,_buf,_copy_out,_tick,_tone,_half
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0x7c70
	ld hl,#0x7600		; nothing in the memory of the game
	ld de,#0x7601
	ld bc,#0x03ff
	ld (hl),#0
	ldir
	ld hl,#0x7d00		; a page and one byte with 7C: every interrupt goes to 7C7C
	ld de,#0x7d01
	ld bc,#0x0100
	ld (hl),#0x7c
	ldir
	ld a,#0x7d
	ld i,a
	ld a,#0xc3
	ld (0x7c7c),a
	ld hl,#irq
	ld (0x7c7d),hl
	im 2
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
irq:	push af			; 50 times a second
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld h,#140
3$:	dec h			; the signal stays for 8 lines of the picture and must not count twice
	jr nz,3$
	pop hl
	pop af
	ei
	ret
_tone:	ld hl,#2000		; about 16 ms
	ld de,(_half)
1$:	ld b,d
	ld c,e
2$:	dec bc
	ld a,b
	or c
	jr nz,2$
	out (0xfe),a		; writing pushes the loudspeaker, reading lets it go
	sbc hl,de
	ret c
	ld b,d
	ld c,e
3$:	dec bc
	ld a,b
	or c
	jr nz,3$
	in a,(0xfe)
	or a
	sbc hl,de
	jr nc,1$
	ret
	.macro quad		; a sign: left upper 1, right upper 2, left lower 4, right lower 8
	xor a
	rl b
	rla
	rl b
	rla
	rl c
	rla
	rl c
	rla
	add a,#<turn
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
_copy_out: push ix
	exx
	ld hl,#0x2400
	exx
	ld ix,#_buf
	ld h,#>turn
	ld d,#23
1$:	ld e,#8
2$:	ld b,0(ix)		; upper line in b, lower line in c
	ld c,8(ix)
	inc ix
	quad
	quad
	quad
	quad
	dec e
	jp nz,2$
	ld bc,#8
	add ix,bc
	dec d
	jp nz,1$
	pop ix
	ret
	.area _TURN (ABS)
	.org 0x4130
turn:	.db 0,8,4,12,2,10,6,14,1,9,5,13,3,11,7,15
	.area _CODE
