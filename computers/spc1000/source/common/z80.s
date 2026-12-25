; z80.s : the quick parts for a picture with a bit for each point, lines one after the other, STRIDE bytes each, from _buf on
	.module draw
	.globl _buf,_gc,_gy,_gy1,_gx0,_gx1,_gstrip,_pats,_sp_src,_sp_w,_sp_h,_sp_c,_sp_s
	.globl _row,_span,_strip_,_line_,_spr_,_rowtab
	.include "size.inc"
	.macro look_at_the_clock	; computers without an interrupt: ask often enough
	.if POLL
	call _poll
	.endif
	.endm
	.macro keep			; the ZX81's ROM needs af', ix and iy while the picture is shown
	.if ZX81
	push af
	.else
	ex af,af'
	.endif
	.endm
	.macro back
	.if ZX81
	pop af
	.else
	ex af,af'
	.endif
	.endm
	.if POLL
	.globl _poll
	.endif
	.area _DATA
keepl:	.ds 1
keepr:	.ds 1
	.area _CODE
; hl = line of _gy
rowaddr: look_at_the_clock
	ld a,(_gy)
	ld l,a
	ld h,#0
	add hl,hl
	ld de,#_rowtab
	add hl,de
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	ret
; a = pattern of the colour for this line
pattern: ld a,(_gc)
	add a,a
	ld e,a
	ld a,(_gy)
	and #1
	or e
	ld e,a
	ld d,#0
	push hl
	ld hl,#_pats
	add hl,de
	ld a,(hl)
	pop hl
	ret
_row:	call rowaddr
	call pattern
	ld (hl),a
	ld d,h
	ld e,l
	inc de
	ld bc,#STRIDE-1
	ldir
	ret
_span:	call rowaddr
	call pattern
	ld c,a			; pattern
	ld a,(_gx0)
	ld b,a
	rrca
	rrca
	rrca
	and #31
	ld d,a			; first byte
	ld e,a
	ld a,l
	add a,e
	ld l,a
	jr nc,1$
	inc h
1$:	ld a,(_gx1)
	rrca
	rrca
	rrca
	and #31
	sub d
	push af			; bytes to go after this one
	ld a,b
	and #7
	ld e,a
	ld d,#0
	push hl
	ld hl,#left
	add hl,de
	ld b,(hl)
	ld a,(_gx1)
	and #7
	ld e,a
	ld hl,#right
	add hl,de
	ld d,(hl)
	pop hl
	pop af
	jr z,one
	ld e,a
	ld a,(hl)		; the left end
	xor c
	and b
	xor (hl)
	push af
	ld a,b
	cpl
	ld b,a
	pop af
	ld a,(hl)
	xor c
	and b
	xor c
	ld (hl),a
	inc hl
	dec e
	jr z,3$
	ld b,e
2$:	ld (hl),c
	inc hl
	djnz 2$
3$:	ld a,d
	cpl
	ld d,a
	ld a,(hl)
	xor c
	and d
	xor c
	ld (hl),a
	ret
one:	ld a,b
	and d
	cpl
	ld b,a
	ld a,(hl)
	xor c
	and b
	xor c
	ld (hl),a
	ret
left:	.db 0xff,0x7f,0x3f,0x1f,0x0f,7,3,1
right:	.db 0x80,0xc0,0xe0,0xf0,0xf8,0xfc,0xfe,0xff
	.if SMALL
; two points wide, column _gstrip, lines _gy to _gy1
_strip_: ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	sub b
	ret c
	inc a
	push af
	call rowaddr
	ld a,(_gstrip)
	ld b,a
	rrca
	rrca
	and #63
	ld e,a
	ld d,#0
	add hl,de
	ld a,b
	and #3
	ld b,a
	ld a,#0xc0
	inc b
	jr 2$
1$:	rrca
	rrca
2$:	djnz 1$
	ld d,a			; which points
	push de
	call pattern
	ld c,a
	ld a,(_gy)
	xor #1
	ld (_gy),a
	call pattern
	ld b,a
	ld a,(_gy)
	xor #1
	ld (_gy),a
	pop de
	pop af
	ld e,a
3$:	ld a,(hl)
	xor c
	and d
	xor (hl)
	ld (hl),a
	ld a,c			; the other pattern
	ld c,b
	ld b,a
	ld a,l
	add a,#STRIDE
	ld l,a
	jr nc,4$
	inc h
4$:	dec e
	jr nz,3$
	ret
	.else
; column _gstrip, lines _gy to _gy1
_strip_:	ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	sub b
	ret c
	inc a
	push af
	call rowaddr
	call pattern
	ld c,a
	ld a,(_gy)
	xor #1
	ld (_gy),a
	call pattern
	ld b,a
	ld a,(_gy)
	xor #1
	ld (_gy),a
	ld a,(_gstrip)
	ld e,a
	ld d,#0
	add hl,de
	ld e,#STRIDE
	pop af
1$:	ld (hl),c
	add hl,de
	dec a
	ret z
	ld (hl),b
	add hl,de
	dec a
	jp nz,1$
	ret
	.endif
; a white line from _gx0,_gy to _gx1,_gy1 (both already in the picture)
_line_:	look_at_the_clock
	ld a,(_gx1)
	ld hl,#_gx0
	cp (hl)
	jr nc,1$
	ld b,(hl)		; from left to right
	ld (hl),a
	ld a,b
	ld (_gx1),a
	ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	ld (_gy),a
	ld a,b
	ld (_gy1),a
1$:	call rowaddr
	ld a,(_gx0)
	ld b,a
	rrca
	rrca
	rrca
	and #31
	add a,l
	ld l,a
	jr nc,2$
	inc h
2$:	ld a,b
	and #7
	push hl
	ld e,a
	ld d,#0
	ld hl,#bits
	add hl,de
	ld c,(hl)		; the point
	pop hl
	ld a,(_gx1)
	sub b
	ld b,a			; across
	exx
	ld de,#STRIDE
	ld a,(_gy)
	ld c,a
	ld a,(_gy1)
	sub c
	jr nc,3$
	neg
	ld de,#-STRIDE
3$:	exx			; de': a line on
	ld d,a			; down
	ld e,b
	cp b
	jr nc,steep
	ld a,b
	srl a
	inc b
flat:	keep
	ld a,(hl)
	or c
	ld (hl),a
	back
	rrc c
	jr nc,4$
	inc hl
4$:	sub d
	jr nc,5$
	add a,e
	push de
	exx
	push de
	exx
	pop de
	add hl,de
	pop de
5$:	djnz flat
	ret
steep:	ld b,d
	srl a
	inc b
	push de
	exx
	push de
	exx
	pop de			; a line on
	exx
	pop de			; d: down, e: across
	exx
st1:	keep
	ld a,(hl)
	or c
	ld (hl),a
	add hl,de
	back
	exx
	sub e
	jr nc,6$
	add a,d
	exx
	rrc c
	jr nc,7$
	inc hl
	djnz st1
	ret
6$:	exx
7$:	djnz st1
	ret
bits:	.db 128,64,32,16,8,4,2,1
; a figure: _sp_h lines of _sp_w bytes from _sp_src (mask, picture), moved to the right by _sp_s, first column _sp_c (with a sign), first line _gy
_spr_:	ld a,(_sp_s)
	ld b,a
	ld a,#0xff		; what stays on the left
	inc b
	jr 2$
1$:	srl a
2$:	djnz 1$
	cpl
	ld (keepl),a
	cpl
	ld (keepr),a
	.if ZX81
	.else
	push iy
	ld a,(_sp_s)		; 8 - s times add hl,hl
	ld e,a
	ld d,#0
	ld hl,#shifts
	add hl,de
	push hl
	pop iy
	.endif
	call rowaddr
	ld a,(_sp_c)
	ld e,a
	rlca
	sbc a,a
	ld d,a
	add hl,de
	ex de,hl		; de: first byte, perhaps left of the picture
	ld hl,(_sp_src)
sline:	look_at_the_clock
	push de
	ld a,(_sp_w)
	ld b,a
	ld a,(_sp_c)
	ld c,a			; column
	ld a,(keepl)
	exx
	ld d,a			; d', e': left over from the byte before
	ld e,#0
	exx
sbyte:	ld a,(hl)
	inc hl
	exx
	call shift
	or d
	ld d,l
	ld b,a
	exx
	ld a,(hl)
	inc hl
	exx
	call shift
	or e
	ld e,l
	ld c,a
	push bc
	exx
	ex (sp),hl		; h: mask, l: picture
	ld a,c
	cp #STRIDE
	jr nc,skip3
	ld a,(de)
	and h
	or l
	ld (de),a
skip3:	pop hl
	inc de
	inc c
	djnz sbyte
	ld a,c			; and the last part
	cp #STRIDE
	jr nc,skip4
	exx
	ld a,(keepr)
	or d
	ld b,a
	ld c,e
	push bc
	exx
	ex (sp),hl
	ld a,(de)
	and h
	or l
	ld (de),a
	pop hl
skip4:	pop de
	ld a,e
	add a,#STRIDE
	ld e,a
	jr nc,skip5
	inc d
skip5:	ld a,(_sp_h)
	dec a
	ld (_sp_h),a
	jr nz,sline
	.if ZX81
	ret
shift:	ld l,a			; a:l = a moved to the right by _sp_s
	ld h,#0
	ld a,(_sp_s)
	or a
	jr z,0$
	push bc
	ld b,a
	ld a,l
	ld l,#0
1$:	srl a
	rr l
	djnz 1$
	pop bc
	ret
0$:	ld a,l
	ld l,h
	ret
	.else
	pop iy
	ret
shift:	ld l,a
	ld h,#0
	jp (iy)
shifts:	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld a,h
	ret
	.endif
; ---- a * b = sq(a + b) - sq(a - b), sq(n) = n * n / 4. The four pages from SQ on are filled by squares()
	.globl _mulu,_mul8,_scale,_squares
_squares: ld hl,#0
	ld de,#SQ*256		; low bytes at SQ, high bytes two pages on
	ld bc,#0		; n
1$:	ld a,l
	ld (de),a
	inc d
	inc d
	ld a,h
	ld (de),a
	dec d
	dec d
	inc bc			; sq(n) - sq(n - 1) = n / 2
	push bc
	srl b
	rr c
	add hl,bc
	pop bc
	inc de
	ld a,b
	cp #2
	jr nz,1$
	ret
; u16 mulu(u8 a, u8 b): a, l, answer in de
_mulu:	ld c,a
	sub l
	jr nc,1$
	neg
1$:	ld e,a
	ld d,#SQ
	ld h,#SQ
	ld a,c
	add a,l
	ld l,a
	jr nc,2$
	inc h
2$:	ld a,(de)
	ld c,a
	ld a,(hl)
	sub c
	ld c,a
	inc h
	inc h
	inc d
	inc d
	ld a,(de)
	ld b,a
	ld a,(hl)
	sbc a,b
	ld d,a
	ld e,c
	ret
; s16 mul8(s8 a, s8 b)
_mul8:	ld b,a
	xor l
	push af
	ld a,l
	or a
	jp p,1$
	neg
	ld l,a
1$:	ld a,b
	or a
	jp p,2$
	neg
2$:	call _mulu
	pop af
	ret p
	xor a
	sub e
	ld e,a
	sbc a,a
	sub d
	ld d,a
	ret
; u16 scale(u16 w, u16 b): w * b / 256, b up to 255
_scale:	push hl
	push de
	ld a,l
	ld l,e
	call _mulu
	ld a,d
	pop hl			; l: b
	pop bc			; b: high byte
	push af
	ld a,b
	call _mulu
	pop af
	add a,e
	ld e,a
	ret nc
	inc d
	ret
