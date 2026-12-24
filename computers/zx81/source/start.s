; start.s : beginning and the copy to the screen, ZX81. Lies in the first line of the BASIC program
	.module start
	.globl s__DATA,_main_,_buf,_copy_out
	.area _HEADER (ABS)
	.org 0x4082
	ld hl,#s__DATA		; nothing in the memory of the game
	ld de,#s__DATA+1
	ld bc,#0x3bf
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
	.macro quad ?l1,?l2,?l3,?l4,?l5	; a sign: left upper 1, right upper 2, left lower 4, right lower 8 turns the others round
	xor a
	rl c
	jr nc,l1
	or #4
l1:	rl c
	jr nc,l2
	or #8
l2:	rl b
	jr nc,l3
	or #1
l3:	rl b
	jr nc,l4
	or #2
l4:	bit 3,a
	jr z,l5
	xor #0x8f
l5:	ld (hl),a
	inc hl
	.endm
; void copy_out(u8* to): two lines of blocks make a line of signs
_copy_out: ld de,#_buf
	ld b,#22
1$:	push bc
	ld b,#8
2$:	push bc
	ld a,(de)		; upper line in b, lower line in c
	ld b,a
	push hl
	ld hl,#8
	add hl,de
	ld a,(hl)
	pop hl
	ld c,a
	inc de
	quad
	quad
	quad
	quad
	pop bc
	dec b
	jp nz,2$
	inc hl
	ex de,hl
	ld bc,#8
	add hl,bc
	ex de,hl
	pop bc
	dec b
	jp nz,1$
	ret
