; start.s : beginning, interrupt and the copy to the screen, SAM Coupe. The program is in the lower 32 KB, the screen at 0x8000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_saa,_clut
	.area _HEADER (ABS)
	.org 0x0000
	di
	jp begin
	.org 0x0038
	keepall
	in a,(0xf9)
	bit 3,a			; from the end of the picture?
	jr nz,1$
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
1$:	backall
	ei
	ret
begin:	ld a,#8			; the screen's memory, second kind of screen: colours for each line
	out (0xfb),a
	ld a,#0x28
	out (0xfc),a
	ld a,#0xff
	out (0xf9),a
	xor a
	out (0xfe),a
	ld sp,#0x7ff0
	ld hl,#0x6000
	ld de,#0x6001
	ld bc,#0x1fff
	ld (hl),a
	ldir
	call _setup
	im 1
	ei
	jp _main_
	areas
_buf	= 0x6800
; void saa(u8 r, u8 v): a, l
_saa:	ld bc,#0x01ff
	out (c),a
	ld b,#0
	out (c),l
	ret
; void clut(u8 n, u8 v)
_clut:	ld b,a
	ld c,#0xf8
	out (c),l
	ret
_copy_out: ld hl,#_buf
	ld de,#0x8000+10*32
	ld a,#172
1$:	.rept 32
	ldi
	.endm
	dec a
	jp nz,1$
	ret
