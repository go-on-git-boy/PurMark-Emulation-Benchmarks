; start.s : start of the program and the interrupt, My Vision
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
	ld a,(0xE002)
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
start:	ld sp,#0xA400
	ld hl,#0xA000
	ld de,#0xA001
	ld bc,#0x07FF
	ld (hl),#0
	ldir
	call _setup
	ld a,(0xE002)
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
