; start.s : start of the program and the interrupt, PV-1000. The squares lie at 0 to 3FFF; the few bytes used here are in places that the chip does not show
	.module start
	.globl _game,_vblank,_setup
	.area _HEAD (ABS)
	.org 0
	di
	jp start
	.org 0x38
	jp frame
	.org 0x4000
; once for each picture, just before it begins
frame:	push af
	in a,(0xFC)
	rra
	jr c,1$
	pop af
	ei
	ret
1$:	out (0xFD),a		; seen
	push bc
	push de
	push hl
	push ix
	push iy
	call _vblank
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
start:	ld sp,#0xC000
	im 1
	ld hl,#0xBB00
	ld de,#0xBB01
	ld bc,#0x04FF
	ld (hl),#0
	ldir
	call _setup
	ei
	call _game
2$:	jr 2$
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
	.area _INITIALIZED
