; an own start ROM for testing without NEC's: first sector of the disc to 0xc000, and go
	.module rom
	.area _HEADER (ABS)
	.org 0
	di
	ld sp,#0xf000
	ld a,#0x91
	out (0xff),a
	xor a
	out (0xfe),a
	ld bc,#0
1$:	djnz 1$
	dec c
	jr nz,1$
	xor a
	call send_cmd
	ld hl,#0xc000
	ld de,#0x0001
	call track
	jp 0xc000
	.include "../io.inc"
	.org 0x79d7
	.db 0x38		; the place where emulators look which model it is
