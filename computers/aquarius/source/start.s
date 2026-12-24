; start.s : beginning, waiting, tone and the copy to the screen, Mattel Aquarius
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_wait,_buf,_copy_out,_tone,_half
	.area _HEADER (ABS)
	.org 0x4000
	ld sp,#0xc000		; the cartridge comes here after unpacking
	ld hl,#0xa000		; nothing in the memory of the game
	ld de,#0xa001
	ld bc,#0x1f00
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	areas
_wait:	ld bc,#551		; a 250th of a second with 3.58 MHz
1$:	dec bc
	ld a,b
	or c
	jr nz,1$
	ret
_tone:	ld hl,#2200		; about 16 ms
	ld de,(_half)
1$:	ld b,d
	ld c,e
2$:	dec bc
	ld a,b
	or c
	jr nz,2$
	ld a,(level)
	xor #1
	ld (level),a
	out (0xfc),a
	or a
	sbc hl,de
	jr nc,1$
	xor a
	ld (level),a
	out (0xfc),a
	ret
_buf	= 0xa800
	.macro two r
	rlc r
	rla
	rlc r
	rla
	.endm
	.macro cell
	xor a
	two d
	two c
	two b
	add a,#<signs
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
_copy_out: push ix
	exx
	ld hl,#0x3028		; the first row is for the name
	exx
	ld ix,#_buf
	ld h,#>signs
	ld a,#24
2$:	push af
	ld a,#STRIDE
1$:	push af
	ld b,0(ix)
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	inc ix
	cell
	cell
	cell
	cell
	pop af
	dec a
	jp nz,1$
	ld bc,#STRIDE*2
	add ix,bc
	pop af
	dec a
	jp nz,2$
	pop ix
	ret
	.area _DATA
level:	.ds 1
	.area _SIGNS (ABS)
	.org 0x4040
; the signs with blocks: upper left 1, upper right 2, middle 4 and 8, lower left 16, lower right 64, and 160. Our numbers: 1 upper right, 2 upper left, 4 and 8 middle, 16 lower right, 32 lower left
signs:
n	= 0
	.rept 64
	.db 0xa0+((n>>1)&1)+((n&1)*2)+(((n>>3)&1)*4)+(((n>>2)&1)*8)+(((n>>5)&1)*16)+(((n>>4)&1)*64)
n	= n+1
	.endm
	.area _CODE
