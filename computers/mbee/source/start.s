; start.s : beginning, clock, sound and the copy to the screen, Microbee
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_bp,_buf,_copy_out,_poll
	.area _HEADER (ABS)
	.org 0x0900
	di
	ld sp,#0x7ff0
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x1fe0
	ld (hl),#0
	ldir
	ld a,#0xff		; the chip for the loudspeaker: every line by itself, all inputs but the loudspeaker and the tape
	out (3),a
	ld a,#0xbd
	out (3),a
	ld a,#7
	out (3),a
	ld hl,#crtc
	ld bc,#0x100c
1$:	ld a,#16
	sub b
	out (c),a
	ld a,(hl)
	inc hl
	out (0x0d),a
	djnz 1$
	call _setup
	jp _main_
; 64 signs a line, 30 lines of 8, 312 lines in all: the picture is dark for 72 lines, so that the game never misses it
crtc:	.db 107,64,79,0x37,38,0,30,33,0,7,0x20,0,0,0,0,0
	areas
_buf	= 0x7000
; the chip says when the beam is outside the picture: fifty times a second. That is the clock, and then a short piece of the note is played
_poll:	push af
	in a,(0x0c)
	and #0x20
	push hl
	ld hl,#was
	cp (hl)
	jr z,9$
	ld (hl),a
	or a
	jr z,9$
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	push de
	push bc
	push ix
	push iy
	ex af,af'
	exx
	push af
	push bc
	push de
	push hl
	call _music
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld c,#0x40
	ld hl,#400		; so long, whatever the note
1$:	ld b,e
2$:	djnz 2$
	ld a,c
	xor #0x40
	ld c,a
	out (2),a
	ld d,#0
	or a
	sbc hl,de
	jr nc,1$
	xor a
	out (2),a
3$:	pop hl
	pop de
	pop bc
	pop af
	exx
	ex af,af'
	pop iy
	pop ix
	pop bc
	pop de
9$:	pop hl
	pop af
	ret
	.area _DATA
was:	.ds 1
	.area _CODE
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
	ld hl,#0xf000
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
	ld a,e
	and #7
	call z,_poll
	dec e
	jp nz,1$
	ld de,#STRIDE*2
	add ix,de
	dec l
	jp nz,2$
	pop ix
	ret
