; start.s : beginning, interrupt and the copy to the screen, Samsung SPC-1000. The program is in the memory from 0000 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_mode,_empty
	.area _HEADER (ABS)
	.org 0x0000
	jp begin
	.org 0x0038
	keepall
	exx
	push bc
	push de
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop hl
	pop de
	pop bc
	exx
	backall
	ei
	reti
	.org 0x0100
begin:	di
	ld sp,#0x7ff0
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0f00
	ld (hl),#0
	ldir
	im 1
	call _setup
	ei
	jp _main_
	areas
_buf	= 0xa000
; void ay(u8 r, u8 v): a, l
_ay:	ld bc,#0x4000
	out (c),a
	inc c
	out (c),l
	ret
; void mode(u8 v)
_mode:	ld bc,#0x2000
	out (c),a
	ret
; void empty(void) : all 6144 bytes of the screen memory, which is on the ports 0000 to 17FF
_empty:	ld bc,#0
	xor a
1$:	out (c),a
	inc c
	jr nz,1$
	inc b
	ld d,a
	ld a,b
	cp #0x18
	ld a,d
	jr nz,1$
	ret
; 172 lines of 32 bytes, from line 10 of the screen on
_copy_out: ld hl,#_buf
	ld bc,#10*32
	ld e,#172
1$:	.rept 31
	ld a,(hl)
	out (c),a
	inc l
	inc c
	.endm
	ld a,(hl)
	out (c),a
	inc hl
	inc bc
	dec e
	jp nz,1$
	ret
