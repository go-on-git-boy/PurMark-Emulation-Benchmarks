; start.s : beginning and the copy to the screen, ABC 80
	.module start
	.globl _main_,_buf,_copy_out
	.area _HEADER (ABS)
	.org 0xc000
	ld sp,#0xfd00		; the computer's own notes are above, among them the count of its clock
	ld hl,#0xf600		; nothing in the memory of the game
	ld de,#0xf601
	ld bc,#0x06e0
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
	.macro cell		; a sign: three pairs of blocks
	xor a
	rl b
	rla
	rl b
	rla
	rl c
	rla
	rl c
	rla
	rl d
	rla
	rl d
	rla
	or #0xc0
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
; the lines on the screen: line 0 to 7 every 128 bytes, 8 to 15 behind each of them, and so on. The first sign of a line says "blocks"
_copy_out: push ix
	ld ix,#_buf
	ld h,#0xc0
	exx
	ld de,#0x7c01
	exx
	xor a
1$:	push af
	exx
	ld l,e
	ld h,d
	exx
	ld e,#9
2$:	ld b,0(ix)
	ld c,10(ix)
	ld d,20(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec e
	jp nz,2$
	ld b,0(ix)
	ld c,10(ix)
	ld d,20(ix)
	cell
	cell
	cell
	ld bc,#21
	add ix,bc
	exx
	ld hl,#128
	add hl,de
	ex de,hl
	ld a,d
	cp #0x80
	jr c,3$
	ld hl,#40-1024
	add hl,de
	ex de,hl
3$:	exx
	pop af
	inc a
	cp #23
	jp nz,1$
	pop ix
	ret
	.area _TURN (ABS)
	.org 0xc0c0
	.db 32,96,48,112,40,104,56,120,36,100,52,116,44,108,60,124
	.db 34,98,50,114,42,106,58,122,38,102,54,118,46,110,62,126
	.db 33,97,49,113,41,105,57,121,37,101,53,117,45,109,61,125
	.db 35,99,51,115,43,107,59,123,39,103,55,119,47,111,63,127
	.area _CODE
