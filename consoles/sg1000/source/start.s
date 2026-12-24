; start.s : start of the program and the interrupt, SG-1000
	.module start
	.globl _game,_vblank,_setup,s__INITIALIZER,l__INITIALIZER,s__INITIALIZED
	.area _HEAD (ABS)
	.org 0
	di
	im 1
	jp start
	.org 0x38
	jp frame
	.org 0x66
	retn
frame:	push af
	push bc
	push de
	push hl
	push ix
	push iy
	in a,(0xBF)
	call _vblank
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
	.org 0x100
start:	ld sp,#0xC400
	ld hl,#0xC000
	ld de,#0xC001
	ld bc,#0x03FF
	ld (hl),#0
	ldir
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
