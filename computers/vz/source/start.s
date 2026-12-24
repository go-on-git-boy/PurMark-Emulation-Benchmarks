; start.s : beginning, interrupt, sound and the copy to the screen, VTech Laser 200 family
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_bp
	.area _HEADER (ABS)
	.org 0x8000
	di
	ld sp,#0xef00
	ld hl,#0xe000		; nothing in the memory of the game
	ld de,#0xe001
	ld bc,#0x17ff
	ld (hl),#0
	ldir
	ld hl,#0xf600		; whatever the interrupt says, it ends at F5F5
	ld de,#0xf601
	ld bc,#256
	ld (hl),#0xf5
	ldir
	ld a,#0xc3
	ld (0xf5f5),a
	ld hl,#irq
	ld (0xf5f6),hl
	ld a,#0xf6
	ld i,a
	im 2
	call _setup
	ld b,#2			; how long is a picture? 50 a second, but MAME's Laser makes 62: there only four of five count
1$:	ld hl,#0
2$:	inc hl
	ld a,(0x6800)
	rla
	jr c,2$
3$:	inc hl
	ld a,(0x6800)
	rla
	jr nc,3$
	djnz 1$
	ld de,#-1830
	add hl,de
	sbc a,a
	inc a
	ld (quick),a
	ei
	jp _main_
	areas
irq:	keepall
	ld a,(quick)
	or a
	jr z,6$
	ld hl,#fifth
	inc (hl)
	ld a,(hl)
	sub #5
	jr nz,6$
	ld (hl),a
	jr 3$
6$:
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld a,#0x20		; the two bits are the two ends of the loudspeaker
	ld (_side),a
	ld hl,#400		; so long, whatever the note
	ld d,#0
1$:	ld a,(_side)
	xor #0x21
	ld (_side),a
	ld c,a
	ld a,(_mode)
	or c
	ld (0x6800),a
	ld b,e
2$:	djnz 2$
	ld b,e
4$:	djnz 4$
	or a
	sbc hl,de
	jr nc,1$
3$:	ld a,(0x6800)		; the request lasts for the pause between two pictures
	rla
	jr nc,3$
	backall
	ei
	ret
_buf	= 0xe800
	.include "quad.s"
	.area _DATA
_side:	.ds 1
_mode::	.ds 1
quick:	.ds 1
fifth:	.ds 1
	.area _CODE
