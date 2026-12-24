; Spectravideo SV-318 and SV-328: a cartridge of 32 KB from address 0 on takes the place of the system's own program
DATA=0x80
CTRL=0x81
STAT=0x85
RAM=0xC000
STACK=0xF000
MAZE=0x0100
	.area _HEADER (ABS)
	.org 0
	di			; the system looks for F3 31 at the beginning of a cartridge
	ld sp,#STACK
	jp first
	.org 0x38
	ei
	reti
	.org 0x66
	retn
	.org 0x70
first:	ld a,#15		; port B of the sound chip chooses the memory: this cartridge below, the computer's own memory above
	out (0x88),a
	ld a,#0xFE
	out (0x8C),a
	ld a,#7			; and it is an output
	out (0x88),a
	ld a,#0xBF
	out (0x8C),a
