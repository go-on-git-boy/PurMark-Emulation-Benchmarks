; cells.asm : 64 by 42 or 48 blocks as letters, three blocks on top of each other in one letter, only the letters that have changed.
; With SCREEN_ they go into the memory of the picture (64 letters a line), without it over a serial line to a terminal of 80 by 24 letters.
; ROWS_ = lines of letters. shapes: eight letters for nothing, below, middle, both, above, above and below, upper two, all.
	SECTION code_compiler
	PUBLIC _copy_out,_old_
	EXTERN _buf,shapes
	IFNDEF SCREEN_
	EXTERN outa
	ENDIF
_copy_out:
	IFDEF SCREEN_
	ld hl,SCREEN_
	ld (place),hl
	ELSE
	IFDEF VT52
	ld a,27			; to the corner, then two lines down
	call outa
	ld a,'H'
	ELSE
	ld a,0x1e
	ENDIF
	call outa
	ld a,10
	call outa
	ld a,10
	call outa
	xor a			; lines and places that the terminal still has to go
	ld (lines),a
	ld (col),a
	ENDIF
	ld hl,_old_
	ld (dst),hl
	ld hl,_buf
	ld a,ROWS_
	ld (rows),a
row:	xor a
	ld (g),a
grp:
	IFDEF ASKS
	EXTERN _poll
	call _poll
	ENDIF
	ld (src),hl
	ld b,(hl)		; eight blocks in three lines
	ld a,l
	add a,8
	ld l,a
	jp nc,x1
	inc h
x1:	ld c,(hl)
	add a,8
	ld l,a
	jp nc,x2
	inc h
x2:	ld a,(hl)
	ld (third),a
	ld hl,(dst)
	ld a,(hl)
	xor b
	ld (hl),b
	ld d,a
	ld a,l
	add a,8
	ld l,a
	jp nc,x3
	inc h
x3:	ld a,(hl)
	xor c
	or d
	ld d,a
	ld (hl),c
	ld a,l
	add a,8
	ld l,a
	jp nc,x4
	inc h
x4:	ld a,(third)
	ld e,(hl)
	ld (hl),a
	xor e
	or d
	jp z,same
	ld d,a			; d = which have changed
	IFDEF SCREEN_
	ld hl,(place)
	ld a,(g)
	add a,a
	add a,a
	add a,a
	add a,l
	ld l,a
	jp n1
nxt:	inc hl
n1:	call index
	ld a,(de)
	ld (hl),a
	ld a,(diff)
	add a,a
	ld d,a
	jp nz,nxt
	ELSE
	push bc
	ld a,(lines)		; down
	or a
	jp z,p2
	ld b,a
	ld a,13
	call outa
p1:	ld a,10
	call outa
	dec b
	jp nz,p1
	xor a
	ld (lines),a
	ld (col),a
p2:	ld hl,col		; to the right: the picture begins at the first place of eight
	ld a,(g)
	cp (hl)
	jp c,p3
	inc (hl)
	ld a,9
	call outa
	jp p2
p3:	pop bc
	ld l,0
nxt:	inc l
	call index
	ld a,(de)
	call outa
	ld a,(diff)
	add a,a
	ld d,a
	jp nz,nxt
	ld a,l
	cp 8
	jp nz,same
	ld hl,col		; the group is written to its end: the terminal stands at the next one
	inc (hl)
	ENDIF
same:	ld hl,(dst)
	inc hl
	ld (dst),hl
	ld hl,(src)
	inc hl
	ld a,(g)
	inc a
	ld (g),a
	cp 8
	jp nz,grp
	IFDEF SCREEN_
	push hl
	ld hl,(place)
	ld de,64
	add hl,de
	ld (place),hl
	pop hl
	ELSE
	ld a,(lines)
	inc a
	ld (lines),a
	ENDIF
	ld de,16
	add hl,de
	push hl
	ld hl,(dst)
	add hl,de
	ld (dst),hl
	pop hl
	ld a,(rows)
	dec a
	ld (rows),a
	jp nz,row
	ret
; de = the letter for the next block of b, c and third. d comes in and goes to diff
index:	ld a,d
	ld (diff),a
	ld a,b
	add a,a
	ld b,a
	ld a,0
	rla
	ld e,a
	ld a,c
	add a,a
	ld c,a
	ld a,e
	rla
	ld e,a
	ld a,(third)
	add a,a
	ld (third),a
	ld a,e
	rla
	add a,shapes%256
	ld e,a
	ld d,shapes/256
	ret
	SECTION bss_page
	ALIGN 256
_old_:	defs 512
	SECTION bss_compiler
src:	defs 2
dst:	defs 2
rows:	defs 1
g:	defs 1
third:	defs 1
diff:	defs 1
	IFDEF SCREEN_
place:	defs 2
	ELSE
lines:	defs 1
col:	defs 1
	ENDIF
