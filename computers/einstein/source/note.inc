	.include "ay.inc"
ayout:	out (0x02),a
	ld a,c
	out (0x03),a
	ret
