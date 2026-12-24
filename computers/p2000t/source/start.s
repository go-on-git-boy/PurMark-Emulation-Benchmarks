; start.s : beginning, interrupt, beeper and the copy to the screen, Philips P2000T
	.module start
	.include "size.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_bp
	.area _HEADER (ABS)
	.org 0x6580
	di
	ld sp,#0xdff0
	ld hl,#0xc000		; nothing in the memory of the game
	ld de,#0xc001
	ld bc,#0x1800
	ld (hl),#0
	ldir
	ld hl,#signs
	ld de,#0xd700
	ld bc,#64
	ldir
	ld hl,#irq
	ld (0xd7ff),hl
	ld a,#0xd7
	ld i,a
	im 2
	call _setup
	ld a,#0x40		; the interrupt comes with the keyboard's
	out (0x10),a
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0xd400
irq:	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ex af,af'
	exx
	push af
	push bc
	push de
	push hl
	xor a
	out (0x10),a
	in a,(0)
	ld a,#0x40
	out (0x10),a
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld c,#0
	ld hl,#250		; so long, whatever the note
1$:	ld b,e
2$:	djnz 2$
	ld a,c
	xor #1
	ld c,a
	out (0x50),a
	ld d,#0
	or a
	sbc hl,de
	jr nc,1$
	xor a
	out (0x50),a
3$:	pop hl
	pop de
	pop bc
	pop af
	exx
	ex af,af'
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	reti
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
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
; three lines of blocks make a line of signs
_copy_out: push ix
	ld ix,#_buf
	ld h,#0xd7
	exx
	ld hl,#0x5001
	ld b,#22
	exx
	ld e,#9
1$:	ld b,0(ix)
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec e
	jp nz,1$
	ld b,0(ix)		; the last byte has three signs, the colour takes the place of one
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	cell
	cell
	cell
	ld de,#STRIDE*2+1
	add ix,de
	ld e,#9
	exx
	ld de,#41
	add hl,de
	dec b
	exx
	jp nz,1$
	pop ix
	ret
	.area _CODE
signs:	.db 32,96,48,112,40,104,56,120,36,100,52,116,44,108,60,124
	.db 34,98,50,114,42,106,58,122,38,102,54,118,46,110,62,126
	.db 33,97,49,113,41,105,57,121,37,101,53,117,45,109,61,125
	.db 35,99,51,115,43,107,59,123,39,103,55,119,47,111,63,127
