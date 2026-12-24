; start.s : beginning and the copy to the screen, ZX81. Lies in the first line of the BASIC program
	.module start
	.include "small.inc"
	.globl s__DATA,_main_,_buf,_copy_out,_setup
_buf	= BUF
	.area _HEADER (ABS)
	.org 0x4082
	ld hl,#s__DATA		; nothing in the memory of the game
	ld de,#s__DATA+1
	ld bc,#0x47f
	ld (hl),#0
	ldir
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
; void copy_out(u8* to): two lines of blocks make a line of signs, four blocks each. SIGNS: for each of 2 by 4 blocks the left sign, 256 on the right one
_copy_out: ex de,hl
	ld hl,#_buf		; at a multiple of 16: the lower line has bit 3 set
	ld a,#22
1$:	push af
	.rept 8
	ld b,(hl)
	set 3,l
	ld c,(hl)
	res 3,l
	inc hl
	push bc
	ld a,c
	rrca
	rrca
	rrca
	rrca
	xor b
	and #0x0f
	xor b
	ld c,a
	ld b,#>SIGNS
	ld a,(bc)
	ld (de),a
	inc de
	inc b
	ld a,(bc)
	ld (de),a
	inc de
	pop bc
	ld a,b
	rlca
	rlca
	rlca
	rlca
	xor c
	and #0xf0
	xor c
	ld c,a
	ld b,#>SIGNS
	ld a,(bc)
	ld (de),a
	inc de
	inc b
	ld a,(bc)
	ld (de),a
	inc de
	.endm
	inc de
	ld bc,#8
	add hl,bc
	pop af
	dec a
	jp nz,1$
	ret
