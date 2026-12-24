	.include "ay.inc"
ayout:	out (0x88),a
	ld a,c
	out (0x8C),a
	ret
