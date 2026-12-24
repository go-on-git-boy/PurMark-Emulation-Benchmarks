; start.s : beginning, clock and the copy to the screen, Exidy Sorcerer
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_buf,_copy_out,_poll
	.area _HEADER (ABS)
	.org 0x0100
	di
	ld sp,#0xbff0
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x1fff
	ld (hl),#0
	ldir
	ld a,#0xc0		; the serial line is the clock: 1200 bits a second, twelve bits a letter (start, eight, parity, two stops)
	out (0xfe),a
	ld a,#0x0f		; the bits of the chip: eight, two stops, parity
	out (0xfd),a
	call _setup
	jp _main_
	areas
_buf	= 0x7000
; a hundred letters a second go out on the serial line, and the chip keeps one in store. When the store is free, a hundredth of a second has gone
_poll:	push af
	in a,(0xfd)
	rrca
	jr nc,1$
	xor a
	out (0xfc),a
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
1$:	pop af
	ret
	.macro cell
	xor a
	rlc b
	rla
	rlc b
	rla
	rlc c
	rla
	rlc c
	rla
	rlc d
	rla
	rlc d
	rla
	add a,#0xc0		; our own 64 signs
	exx
	ld (hl),a
	inc hl
	exx
	.endm
; three lines of blocks make a line of signs. The 30th line is for letters
_copy_out: push ix
	ld ix,#_buf
	exx
	ld hl,#0xf080
	exx
	ld l,#29
2$:	ld e,#16
1$:	ld b,0(ix)
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	inc ix
	cell
	cell
	cell
	cell
	call _poll
	dec e
	jp nz,1$
	ld de,#STRIDE*2
	add ix,de
	dec l
	jp nz,2$
	pop ix
	ret
