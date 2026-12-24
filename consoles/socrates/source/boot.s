; boot.s : our own start program, for emulators. Looks for the cartridge's sign and starts it
	.module boot
	.area _HEADER (ABS)
	.org 0
	di
	ld a,#0x10
	out (0),a
	ld hl,(0x7ff0)
	ld de,#0x55aa
	or a
	sbc hl,de
1$:	jr nz,1$
	jp 0x4000
	.org 0x38
	ei
	ret
	.area _CODE
	.area _DATA
