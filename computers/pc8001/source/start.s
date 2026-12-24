; start.s : beginning, waiting and the copy to the screen, NEC PC-8001
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_wait,_buf,_copy_out
	.area _HEADER (ABS)
	.org 0x8000
	di
	ld sp,#0xe800
	ld hl,#0xd400		; nothing in the memory of the game
	ld de,#0xd401
	ld bc,#0x1300
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	areas
_wait:	ld bc,#DELAY		; a 250th of a second. The picture takes a part of the processor's time
1$:	dec bc
	ld a,b
	or c
	jr nz,1$
	ret
_buf	= 0xd800
	.macro four
	rlc e
	rla
	rlc d
	rla
	rlc c
	rla
	rlc b
	rla
	.endm
	.macro cell
	xor a
	four
	four
	rlca
	rlca
	rlca
	rlca
	ld (hl),a
	inc hl
	.endm
_copy_out: push ix
	ld ix,#_buf
	ld hl,#0xe800
	ld a,#24
2$:	push af
	ld a,#STRIDE
1$:	push af
	ld b,0(ix)
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	ld e,STRIDE*3(ix)
	inc ix
	cell
	cell
	cell
	cell
	pop af
	dec a
	jp nz,1$
	ld bc,#STRIDE*3
	add ix,bc
	ld bc,#40
	add hl,bc
	pop af
	dec a
	jp nz,2$
	pop ix
	ret
