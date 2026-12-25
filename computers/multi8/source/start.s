; start.s : beginning, waiting and the copy to the screen, Mitsubishi Multi 8
	.module start
	.globl _main_,_buf,_old,_bank,_copy_out,_setup,_wait
	.area _HEADER (ABS)
	.org 0xc000
	di
	ld sp,#0xfff0
	ld hl,#0xf200		; nothing in the memory of the game
	ld de,#0xf201
	ld bc,#0x0bff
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
_wait:	ld bc,#612		; with the call one 250th of a second at 4 MHz
1$:	dec bc
	ld a,b
	or c
	jp nz,1$
	ret
; one line of eight blocks: c = which of them are on
	.macro line_
	.rept 8
	rlc c
	sbc a,a
	ld (hl),a
	inc hl
	.endm
	.endm
; 56 lines of eight bytes, each a block of eight by three points. Only what has changed goes out
_copy_out: push ix
	ld ix,#_bank
	ld de,#_buf
	ld hl,#0x8000+8*80+8
	exx
	ld hl,#_old
	exx
	ld b,#56
1$:	ld a,0(ix)
	inc ix
	out (0x2a),a
	exx
	ld b,#8
	exx
2$:	ld a,(de)
	exx
	ld c,(hl)
	ld (hl),a
	inc hl
	cp c
	exx
	jr nz,3$
	ld a,l
	add a,#8
	ld l,a
	jp nc,4$
	inc h
	jp 4$
3$:	ld c,a
	push de
	line_
	ld de,#72
	add hl,de
	line_
	ld de,#72
	add hl,de
	line_
	ld de,#-160
	add hl,de
	pop de
4$:	inc de
	exx
	dec b
	exx
	jp nz,2$
	push de
	ld de,#240-64
	add hl,de
	pop de
	dec b
	jp nz,1$
	xor a
	out (0x2a),a
	pop ix
	ret
