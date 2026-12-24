; start.s : beginning, interrupt and the copy to the screen, Videoton TVC. The program stays where the tape brings it, the screen is at 0x8000, the memory of the game at 0xc000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp,_lut
	.area _HEADER (ABS)
	.org 0x1a03
	di
	ld a,#0x90		; memory, memory, screen, memory
	out (0x02),a
	ld (3),a
	ld sp,#0xfff0
	ld hl,#0xc000
	ld de,#0xc001
	ld bc,#0x3f00
	ld (hl),#0
	ldir
	ld a,#0xc3
	ld (0x38),a
	ld hl,#irq
	ld (0x39),hl
	ld hl,#crtc
	ld b,#16
	xor a
1$:	out (0x70),a
	ld c,a
	ld a,(hl)
	out (0x71),a
	inc hl
	ld a,c
	inc a
	djnz 1$
	call _setup
	im 1
	out (0x07),a
	ei
	jp _main_
crtc:	.db 0x63,0x40,0x4b,0x32,0x4d,0x02,0x3c,0x42,0x00,0x03,0x03,0x03,0x00,0x00,0x0e,0xff
irq:	keepall
	out (0x07),a
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	ret
	areas
_buf	= 0xc800
; void outp(u8 port, u8 v)
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
; every eight points become two bytes, from the table of this part of the picture. _lut: lines and table, 0 at the end
_copy_out: push ix
	ld ix,#_lut
	ld de,#_buf
	ld bc,#0x8000+34*64
1$:	ld a,0(ix)
	or a
	jp z,3$
	ld h,1(ix)
	inc ix
	inc ix
2$:	push af
	.rept 32
	ld a,(de)
	inc de
	ld l,a
	ld a,(hl)
	ld (bc),a
	inc bc
	inc h
	ld a,(hl)
	ld (bc),a
	inc bc
	dec h
	.endm
	pop af
	dec a
	jp nz,2$
	jp 1$
3$:	pop ix
	ret
