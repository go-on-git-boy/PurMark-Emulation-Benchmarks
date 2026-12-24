; start.s : start of the program and the interrupts, Master System and Game Gear
	.module start
	.globl _game,_vblank,_setup,_line_now,_line_first,s__INITIALIZER,l__INITIALIZER,s__INITIALIZED
	.area _HEAD (ABS)
	.org 0
	di
	im 1
	jp start
	.org 0x38
	ex af,af'
	in a,(0xBF)
	rlca
	jr c,frame
	exx
	dec b			; the first one is half way down: from the second on, every other line
	jr nz,wait
	inc b
	ld a,(hl)
	inc hl
	out (0xBF),a
	ld a,#0x88
	out (0xBF),a
	ld a,(hl)
	inc hl
	out (0xBF),a
	ld a,#0x82
	out (0xBF),a
	exx
	ex af,af'
	ei
	ret
wait:	ld a,#1
	out (0xBF),a
	ld a,#0x8A
	out (0xBF),a
	exx
	ex af,af'
	ei
	ret
	.org 0x66
	retn
frame:	push af
	push bc
	push de
	push hl
	push ix
	push iy
	call _vblank
	exx
	ld hl,(_line_now)
	ld a,(_line_first)
	ld e,a
	ld d,#0
	add hl,de
	ld b,#2
	exx
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ex af,af'
	ei
	ret
	.org 0x100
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
	ld a,#0x9F
	out (0x7F),a
	ld a,#0xBF
	out (0x7F),a
	ld a,#0xDF
	out (0x7F),a
	ld a,#0xFF
	out (0x7F),a
	call _setup
	in a,(0xBF)
	ei
	call _game
1$:	jr 1$
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
	.area _INITIALIZED
