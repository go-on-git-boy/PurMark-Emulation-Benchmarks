; boot.s : the first sector of the disc. The computer's ROM puts it at 0xc000 and goes there
	.module boot
	.area _HEADER (ABS)
	.org 0xc000
	di
	ld sp,#0xf000
	ld a,#0x1b		; memory instead of the ROMs
	out (0x31),a
	ld hl,#0x4000
	ld d,#1
1$:	push de
	ld e,#16
	call track
	pop de
	inc d
	ld a,d
	cp #1+TRACKS
	jr nz,1$
	jp 0x4000
	.include "io.inc"
