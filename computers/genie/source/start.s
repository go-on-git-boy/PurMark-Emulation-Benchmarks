; start.s : beginning, waiting and the copy to the screen, EACA Colour Genie
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_wait
	.area _HEADER (ABS)
	.org 0x5800
	di
	ld sp,#0xb800
	ld hl,#0xaa40		; nothing in the memory of the game
	ld de,#0xaa41
	ld bc,#0x0d00
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	areas
_wait:	ld bc,#339		; a 250th of a second with 2.2 MHz
1$:	dec bc
	ld a,b
	or c
	jr nz,1$
	ret
_buf	= 0xae00
	.include "quad.s"
