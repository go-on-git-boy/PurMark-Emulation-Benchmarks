; start.s : beginning, clock and the copy to the screen, Nascom 2
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_buf,_copy_out,_poll
	.area _HEADER (ABS)
	.org 0x1000
	di
	ld sp,#0x8ff0
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x2fe0
	ld (hl),#0
	ldir
	call _setup
	call letter		; how fast is the serial line? A switch on the board makes it 1200 or 300 bits a second
	call letter
	ld hl,#0
	ld bc,#0x4002
1$:	inc hl
	in a,(c)
	and b
	jr z,1$
	xor a
	out (1),a
	ld a,h			; 1200: about 900 times round, 300: about 3650
	cp #7
	ld a,#1
	jr c,2$
	ld a,#4
2$:	ld (each),a
	jp _main_
letter:	in a,(2)
	and #0x40
	jr z,letter
	xor a
	out (1),a
	ret
	areas
	.area _DATA
each:	.ds 1
	.area _CODE
_buf	= 0x7000
; 109 letters a second go out on the serial line, and the chip keeps one in store. When the store is free, a letter's time (eleven bits, 1202 a second, or four times as long) has gone
_poll:	push af
	in a,(2)
	and #0x40
	jr z,1$
	xor a
	out (1),a
	push hl
	ld hl,(_tick)
	ld a,(each)
	add a,l
	ld l,a
	jr nc,2$
	inc h
2$:	ld (_tick),hl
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
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
; three lines of blocks make a line of signs. The computer shows 48 of 64 signs, and its top line comes last in the memory
_copy_out: push ix
	ld ix,#_buf
	ld h,#>signs
	exx
	ld hl,#0x0bca
	exx
	ld a,#15
2$:	push af
	ld e,#12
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
	call _poll
	ld de,#STRIDE*2
	add ix,de
	exx
	ld de,#16
	add hl,de
	ld a,h
	cp #0x0c
	jr c,3$
	ld hl,#0x080a
3$:	exx
	pop af
	dec a
	jp nz,2$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x5f00
signs:
	.db 192,224,196,228,208,240,212,244,194,226,198,230,210,242,214,246
	.db 200,232,204,236,216,248,220,252,202,234,206,238,218,250,222,254
	.db 193,225,197,229,209,241,213,245,195,227,199,231,211,243,215,247
	.db 201,233,205,237,217,249,221,253,203,235,207,239,219,251,223,255
