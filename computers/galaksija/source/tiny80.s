; tiny80.s : what draws, for a Z80 and as short as possible. 64 by 45 blocks, 8 bytes a line
	.module tiny80
	.globl _buf,_x0,_y0,_x1,_y1,_pat,_fill,_line,_put,_march,_mx,_my,_mlx,_mly,_MAZE
	.area _DATA
_x0:	.ds 1
_y0:	.ds 1
_x1:	.ds 1
_y1:	.ds 1
_pat:	.ds 1
_mx:	.ds 2
_my:	.ds 2
_mlx:	.ds 2
_mly:	.ds 2
dx:	.ds 1
sx:	.ds 1
dy:	.ds 1
sy:	.ds 1
	.area _CODE
; point d = x, e = y, if it is on the picture; keeps bc and de
_put:	ld d,a			; put(a = x, l = y)
	ld e,l
point:	ld a,d
	cp #64
	ret nc
	ld a,e
	cp #45
	ret nc
	push bc
	call place
	or (hl)
	ld (hl),a
	pop bc
	ret
; hl = the byte of d, e; a = its bit
place:	ld l,e
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	ld a,d
	rrca
	rrca
	rrca
	and #7
	ld c,a
	ld b,#0
	add hl,bc
	ld bc,#_buf
	add hl,bc
	ld a,d
	and #7
	ld b,a
	inc b
	ld a,#1
1$:	rrca
	djnz 1$
	ret
; lines _y0 to _y1, places _x0 to _x1, what is off the picture left out; _pat: two bits for the even lines (1: odd places, 2: even ones), two for the odd ones
_fill:	ld hl,#_x0
	bit 7,(hl)
	jr z,1$
	ld (hl),#0
1$:	ld hl,#_x1
	bit 7,(hl)
	ret nz
	ld a,(hl)
	cp #64
	jr c,2$
	ld (hl),#63
2$:	ld de,(_x0)		; d = y0, e = x0
	ld a,(hl)
	sub e
	ret c
	inc a
	ld c,a			; how many
3$:	ld a,(_y1)		; c: how many
	cp d
	ret c
	ld a,d
	cp #45
	ret nc
	push de
	push bc
	ld e,d
	ld d,a
	rra
	ld a,(_pat)
	jr nc,4$
	rra
	rra
4$:	ld b,#0
	rra
	jr nc,5$
	ld b,#0xaa
5$:	rra
	ld a,b
	jr nc,6$
	or #0x55
6$:	ld (dx),a
	ld a,(_x0)
	ld d,a
	push bc
	call place
	pop bc
	ld e,a
	ld a,(dx)
	ld d,a
7$:	ld a,e			; eight at once?
	rla
	jr nc,8$
	ld a,c
	sub #8
	jr c,8$
	ld c,a
	ld (hl),d
	inc hl
	jr 9$
8$:	ld a,(hl)		; one place: d where the bit of e is
	xor d
	or e
	xor e
	xor d
	ld (hl),a
	dec c
	rrc e
	jr nc,9$
	inc hl
9$:	ld a,c
	or a
	jr nz,7$
	pop bc
	pop de
	inc d
	jr 3$
; points from _x0, _y0 to _x1, _y1
_line:	ld de,(_x0)
	ld a,e			; d = x, e = y
	ld e,d
	ld d,a
	ld hl,#dx
	ld a,(_x1)
	sub d
	call way
	ld a,(_y1)
	sub e
	call way
	ld a,(dx)		; the longer one
	ld hl,#dy
	cp (hl)
	jr nc,1$
	ld a,(hl)
1$:	ld b,a
	ld (_pat),a
	srl a
	ld c,a			; how far on the way to the next x, and in l to the next y
	ld l,a
2$:	push hl
	call point
	pop hl
	ld a,b
	or a
	ret z
	dec b
	ld a,(_pat)
	ld h,a
	ld a,(dx)
	add a,c
	jr c,3$
	cp h
	jr c,4$
3$:	sub h
	ld c,a
	ld a,(sx)
	add a,d
	ld d,a
	jr 5$
4$:	ld c,a
5$:	ld a,(dy)
	add a,l
	jr c,6$
	cp h
	jr c,7$
6$:	sub h
	ld l,a
	ld a,(sy)
	add a,e
	ld e,a
	jr 2$
7$:	ld l,a
	jr 2$
; a: difference; its size to (hl), 1 or -1 behind it
way:	ld b,#1
	jp p,1$
	neg
	ld b,#-1
1$:	ld (hl),a
	inc hl
	ld (hl),b
	inc hl
	ret
; u8 march(void): steps to the next wall
_march:	ld c,#0
1$:	inc c
	ld hl,(_my)
	ld de,(_mly)
	add hl,de
	ld (_my),hl
	ld a,h
	and #7
	ld hl,#_MAZE
	ld e,a
	ld d,#0
	add hl,de
	ld b,(hl)
	ld hl,(_mx)
	ld de,(_mlx)
	add hl,de
	ld (_mx),hl
	ld a,h
	and #7
	inc a
2$:	rrc b
	dec a
	jr nz,2$
	jr nc,1$
	ld a,c
	ret
