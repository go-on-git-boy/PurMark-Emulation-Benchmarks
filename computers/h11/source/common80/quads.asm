; quads.asm : 64 by 24 or 28 blocks as letters, four blocks (two by two) in one letter, 32 letters a line, only the groups that have changed.
; SCREEN_ = the memory of the picture, ROWS_ = lines of letters. shapes: sixteen letters, bit 3 = above on the left, 2 = above on the right, 1 = below on the left, 0 = below on the right
	SECTION code_compiler
	PUBLIC _copy_out,_old_
	EXTERN _buf,shapes
_copy_out:
	ld hl,SCREEN_
	ld (place),hl
	ld hl,_old_
	ld (dst),hl
	ld hl,_buf
	ld a,ROWS_
	ld (rows),a
row:	ld a,8
	ld (g),a
grp:	ld b,(hl)		; eight blocks in two lines, buf and old_ lie in one page each
	ld a,l
	add a,8
	ld l,a
	ld c,(hl)
	sub 7
	ld (src),a		; the next one
	ld hl,(dst)
	ld a,(hl)
	xor b
	ld (hl),b
	ld d,a
	ld a,l
	add a,8
	ld l,a
	ld a,(hl)
	xor c
	ld (hl),c
	or d
	ld hl,(place)
	jp z,same
	call four
	call four
	call four
	call four
	jp next
same:	ld de,4
	add hl,de
next:	ld (place),hl
	ld hl,dst
	inc (hl)
	ld a,(src)
	ld l,a
	ld h,_buf/256
	ld a,(g)
	dec a
	ld (g),a
	jp nz,grp
	ld a,l			; over the second line
	add a,8
	ld l,a
	ld a,(dst)
	add a,8
	ld (dst),a
	ld a,(rows)
	dec a
	ld (rows),a
	jp nz,row
	ret
; the letter for the first two blocks of b and c to (hl)
four:	xor a
	ld e,a
	ld a,b
	add a,a
	ld b,a
	ld a,e
	rla
	ld e,a
	ld a,b
	add a,a
	ld b,a
	ld a,e
	rla
	ld e,a
	ld a,c
	add a,a
	ld c,a
	ld a,e
	rla
	ld e,a
	ld a,c
	add a,a
	ld c,a
	ld a,e
	rla
	add a,shapes%256
	ld e,a
	ld d,shapes/256
	ld a,(de)
	ld (hl),a
	inc hl
	ret
	SECTION bss_page
	ALIGN 256
_old_:	defs 256
	SECTION bss_compiler
src:	defs 1
dst:	defs 2
rows:	defs 1
g:	defs 1
place:	defs 2
