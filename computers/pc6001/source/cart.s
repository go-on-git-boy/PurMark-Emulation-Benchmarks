; cart.s : the beginning of the cartridge
	.area CART (ABS)
	.org 0x4000
	.ascii "AB"
	.dw go
go:	di
	ld a,#5			; the cartridge at 6000 as well, not the letters
	out (0x93),a
	ld hl,#packed
	ld de,#0x9a00
	call unlz
	jp 0x9a00
lzd	= 0x9000
	.include "unlz80.s"
packed:
