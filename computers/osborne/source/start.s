; start.s : beginning, clock and the copy to the screen, Osborne 1
	.module start
	.globl _main_,_buf,_copy_out,_tick,_poll,_setup
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0xeff0
	ld hl,#0x7800		; nothing in the memory of the game
	ld de,#0x7801
	ld bc,#0x07ff
	ld (hl),#0
	ldir
	out (0),a		; the ROM and the chips below 4000 (hexadecimal)
	out (3),a
	call _setup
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
; the picture chip's signal at the end of every picture, 60 times a second, stays until it is read
_poll:	push af
	ld a,(0x2c01)
	rlca
	jr nc,1$
	ld a,(0x2c00)
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
1$:	pop af
	ret
	.macro cell
	xor a
	rl c
	rla
	rl c
	rla
	rl b
	rla
	rl b
	rla
	or #0xf0
	exx
	ld l,a
	ld a,(hl)
	ld (de),a
	inc de
	exx
	.endm

; two lines of blocks make a line of letters
_copy_out: push ix
	ld ix,#_buf
	exx
	ld h,#>signs
	ld de,#0xf002
	exx
	ld e,#23
1$:	call _poll
	ld d,#12
2$:	ld c,0(ix)
	ld b,12(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec d
	jp nz,2$
	ld bc,#12
	add ix,bc
	exx
	ld a,e
	add a,#80
	ld e,a
	jr nc,3$
	inc d
3$:	exx
	dec e
	jp nz,1$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x77f0
signs:	.db 32,7,6,24,20,4,2,3,18,14,1,26,23,5,17,22	; left upper 8, right upper 4, left lower 2, right lower 1
