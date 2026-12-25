; start.s : beginning, the television picture and the copy to it, Sinclair ZX80
	.module start
	.globl _main_,_buf,_copy_out,_field
	.area _HEADER (ABS)
	.org 0x4090
	di
	ld sp,#0x7ffe
	ld a,#0x0e		; where the letters are
	ld i,a
	im 1
	ld hl,#0x7700		; nothing in the memory of the game
	ld de,#0x7701
	ld bc,#0x02ff
	ld (hl),#0
	ldir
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
; one television picture. The processor runs through the lines of signs in the copy of the memory above C000: the computer turns every one into points
; and gives the processor "do nothing"; at the end of a line it waits for the interrupt, whose routine in the ROM (0038) counts lines (c) and lines of signs (b)
_field:	push ix
	out (0xff),a		; end of the vertical signal
	ld a,#0xe9
	ld b,#25		; 48 empty lines, then 24 lines of signs
	ld c,#48
	ld hl,#0x7b80+0x8000
	call lines
	ld a,#0xec
	inc b
	dec hl
	ld c,#47		; and 47 empty lines
	call lines
	in a,(0xfe)		; begin of the vertical signal
	ld b,#0
1$:	djnz 1$			; 23 lines long
	ld b,#90
2$:	djnz 2$
	pop ix
	ret
lines:	ld r,a
	ld a,#0xdd
	ei
	jp (hl)
	.macro quad		; a sign out of two blocks of the upper line (c) and two of the lower one (b)
	xor a
	rl c
	rla
	rl c
	rla
	rl b
	rla
	rl b
	rla
	exx
	ld l,a
	ld a,(hl)
	ld (de),a
	inc de
	exx
	.endm
; two lines of blocks make a line of signs
_copy_out: push ix
	ld ix,#_buf
	exx
	ld h,#>signs
	ld de,#0x7b81
	exx
	ld e,#22
1$:	ld d,#8
2$:	ld c,0(ix)
	ld b,8(ix)
	inc ix
	quad
	quad
	quad
	quad
	dec d
	jp nz,2$
	ld bc,#8
	add ix,bc
	exx
	inc de
	exx
	dec e
	jp nz,1$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x7a00
signs:	; left upper 8, right upper 4, left lower 2, right lower 1
	.db 0,7,6,3,5,133,8,132,4,136,2,134,131,135,130,128
