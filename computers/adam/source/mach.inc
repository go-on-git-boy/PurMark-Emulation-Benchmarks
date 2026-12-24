; Coleco Adam: a cartridge at 0x8000, started at once (55 AA) in its game mode
DATA=0xBE
CTRL=0xBF
STAT=0xBF
RAM=0x7000
STACK=0x7F00
MAZE=0x8100
	.area _HEADER (ABS)
	.org 0x8000
	.db 0x55,0xAA
	.dw 0,0,0,0,go
	jp r08
	jp r08
	jp r08
	jp r08
	jp r08
	jp r08
	jp r08
	jp nmi
	.org 0x8030
r08:	ei
	ret
nmi:	push af
	in a,(0xBF)
	pop af
	retn
