; start.s : beginning, interrupt and the copy to the screen, Enterprise. A cartridge of 32 KB that copies itself to memory: the program is in the lower 32 KB, the screen at 0x8000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp
	.area _HEADER (ABS)
	.org 0x0000		; seen at 0xc000 while it is a cartridge
	.ascii "EXOS_ROM"
	.dw 0
	ld a,c			; the computer calls here with a number: 1 = after everything has started
	cp #1
	ret nz
	di
	jr take
	.org 0x0038
	keepall
	ld a,#0x30		; the interrupt from the picture chip again
	out (0xb4),a
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	ret
take:	ld a,#0xfc		; memory blocks 0xfc and 0xfd to the lower half, every computer has them
	out (0xb0),a
	inc a
	out (0xb1),a
	in a,(0xb3)		; the second half of the cartridge
	inc a
	out (0xb2),a
	ld sp,#0x7ff0
	ld hl,#0xc000
	ld de,#0
	ld bc,#0x4000
	ldir
	ld hl,#0x8000
	ld bc,#0x2000
	ldir
	jp begin
begin:	ld a,#0xfe		; the screen's memory
	out (0xb2),a
	ld a,#4			; no waiting for the memory
	out (0xbf),a
	ld hl,#0x6000
	ld de,#0x6001
	ld bc,#0x1fff
	ld (hl),#0
	ldir
	call _setup
	ld a,#0x30
	out (0xb4),a
	im 1
	ei
	jp _main_
	areas
_buf	= 0x6800
; void outp(u8 port, u8 v)
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
_copy_out: ld hl,#_buf
	ld de,#0x8000
	ld a,#172
1$:	.rept 32
	ldi
	.endm
	dec a
	jp nz,1$
	ret
