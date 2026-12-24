; start.s : beginning, interrupt and the copy to the screen, Bandai RX-78. A cartridge at 0x2000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp,_lut
	.area _HEADER (ABS)
	.org 0x2000
	.db 1,0,0
	di
	ld sp,#0xe9e0
	ld hl,#0xb000
	ld de,#0xb001
	ld bc,#0x39df
	ld (hl),#0
	ldir
	ld hl,#0xea00		; whatever the interrupt says, it ends at 0xe9e9
	ld de,#0xea01
	ld bc,#256
	ld (hl),#0xe9
	ldir
	ld a,#0xc3
	ld (0xe9e9),a
	ld hl,#irq
	ld (0xe9ea),hl
	ld a,#0xea
	ld i,a
	call _setup
	xor a
	out (0xf3),a
	out (0xf4),a
	im 2
	ei
	jp _main_
irq:	keepall
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	ret
	areas
_buf	= 0xbc00
; void outp(u8 port, u8 v)
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
; the screen wants the lowest bit on the left: a table at 0xe800. _lut: lines and planes, 0 at the end
_copy_out: ld de,#_buf
	ld bc,#0xeec0+6*24
	ld hl,#_lut
1$:	ld a,(hl)
	or a
	ret z
	inc hl
	push af
	ld a,(hl)
	out (0xf2),a
	inc hl
	pop af
	push hl
	ld h,#0xe8
2$:	push af
	.rept 24
	ld a,(de)
	inc de
	ld l,a
	ld a,(hl)
	ld (bc),a
	inc bc
	.endm
	pop af
	dec a
	jp nz,2$
	pop hl
	jp 1$
