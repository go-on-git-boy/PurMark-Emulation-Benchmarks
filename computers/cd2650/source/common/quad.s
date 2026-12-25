; quad.s : copy to a screen with four colours, 2 bits a point, from the picture with 1 bit a point. SCR first byte, SW bytes in a line, DOUBLE 1: each line twice, QT a page:
; from 0 on 16 bytes for each pair of colours, from 128 on the pair (times 16) for every line. Written by look() in quad.c
	.globl _copy_out,_buf,_qt
_qt	= QT*256
	.macro half
	ld c,a
	ld a,(bc)
	ld (de),a
	inc de
	.endm
_copy_out: push ix
	ld ix,#QT*256+128
	ld hl,#_buf
	ld de,#SCR
	ld b,#QT
1$:	ld c,0(ix)
	inc ix
	.rept STRIDE
	ld a,(hl)
	rlca
	rlca
	rlca
	rlca
	xor c
	and #15
	xor c
	half
	ld a,(hl)
	xor c
	and #15
	xor c
	half
	inc hl
	.endm
	.if DOUBLE
	push hl
	ld hl,#-2*STRIDE
	add hl,de
	.if SW-2*STRIDE
	ex de,hl
	ld bc,#SW-2*STRIDE
	add hl,bc
	ex de,hl
	.endif
	ld bc,#2*STRIDE
	ldir
	ld b,#QT
	pop hl
	.endif
	.if SW-2*STRIDE
	ex de,hl
	push bc
	ld bc,#SW-2*STRIDE
	add hl,bc
	pop bc
	ex de,hl
	.endif
	push bc
	push ix
	pop bc
	ld a,c
	pop bc
	cp #128+LINES
	jp nz,1$
	pop ix
	ret
