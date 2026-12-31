; draw.s : the quick parts. Two points in a byte, the left one in the lower half, 128 bytes a line
	.module draw
	.include "size.inc"
	.globl _gc,_gy,_gy1,_gx0,_gx1,_gstrip,_sp_src,_sp_n,_sp_gap,_sp_h,_sp_c,_base,keep
	.globl _row,_span,_strip_,_line_,_spr_,_fill,_wipe,_rowptr,_pal,_pixels
	.area _DATA
bank:	.ds 1
sps:	.ds 3
	.area _CODE
; hl = first byte of line _gy, a and h used. The right part of the memory is shown at C000
rowaddr: ld a,(_gy)
	add a,#TOP
	ld h,a
	rlca
	ld a,(_base)
	jr nc,1$
	add a,#4
1$:	ld (bank),a
	out (8),a
	ld a,h
	and #0x7f
	rra
	ld h,a
	ld a,#0x30		; column 24, and the lowest bit of the line
	rra
	ld l,a
	set 7,h
	set 6,h
	ret
_rowptr: call rowaddr
	ex de,hl
	ret
	.macro down ?m		; hl a line on
	ld a,l
	add a,#128
	ld l,a
	jr nc,m
	inc h
	call z,more
m:
	.endm
more:	ld a,(bank)
	add a,#4
	ld (bank),a
	out (8),a
	ld h,#0xc0
	ret
; e, d = the colour's two halves, on odd lines the other way round
pattern: ld a,(_gy)
	rrca
	ld a,(_gc)
	jr nc,1$
	rlca
	rlca
	rlca
	rlca
1$:	ld e,a
	ld d,a
	ret
; a pairs of bytes from hl on = de. An interrupt in between spoils the two bytes before hl, so these are kept
pairs:	dec hl
	ld b,(hl)
	dec hl
	ld c,(hl)
	push bc
	push hl
	ld (sps),sp
	inc hl
	inc hl
	ld c,a
	ld b,#0
	add hl,bc
	add hl,bc
	ld sp,hl
	ld hl,#pushes+64
	or a
	sbc hl,bc
	jp (hl)
pushes:	.rept 64
	push de
	.endm
	ld sp,(sps)
	pop hl
	pop bc
	ld (hl),c
	inc hl
	ld (hl),b
	ret
_row:	call rowaddr
	call pattern
	ld a,#40
	jp pairs
; void fill(u8 n) : n lines from _gy on, both halves of _gc the same
_fill:	or a
	ret z
	push af
	call rowaddr
	call pattern
	pop af
	ld (sps+2),a
1$:	dec hl			; as in pairs
	ld b,(hl)
	dec hl
	ld c,(hl)
	push hl
	ld a,#82
	add a,l
	ld l,a
	exx
	ld hl,#0
	add hl,sp
	exx
	ld sp,hl
	.rept 40
	push de
	.endm
	exx
	ld sp,hl
	exx
	pop hl
	ld (hl),c
	inc hl
	ld (hl),b
	inc hl
	down
	ld a,(sps+2)
	dec a
	ld (sps+2),a
	jp nz,1$
	ret
; the whole picture black, the borders too
_wipe:	ld a,(_base)
	ld c,#128
	call 1$
	ld a,(_base)
	add a,#4
	ld c,#100
1$:	out (8),a
	ld hl,#0xc000
	ld de,#0
2$:	push bc
	push hl
	ld a,#64
	call pairs
	pop hl
	ld bc,#128
	add hl,bc
	pop bc
	dec c
	jr nz,2$
	ret
_span:	call rowaddr
	call pattern
	ld a,(_gx0)
	ld b,a
	srl a
	add a,l
	ld l,a
	bit 0,b
	jr z,1$
	ld a,(hl)		; an odd point to begin with
	xor e
	and #0x0f
	xor e
	ld (hl),a
	inc l
	inc b
1$:	ld a,(_gx1)
	inc a
	sub b			; points to go
	ret z
	ret c
	srl a
	push af
	jr z,3$
	bit 0,a
	jr z,2$
	ld (hl),e
	inc l
2$:	srl a
	jr z,3$
	push hl
	push af
	call pairs
	pop af
	pop hl
	add a,a
	add a,l
	ld l,a
3$:	pop af
	ret nc
	ld a,(hl)		; one is left
	xor e
	and #0xf0
	xor e
	ld (hl),a
	ret
; eight points wide, column _gstrip, lines _gy to _gy1
_strip_: ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	sub b
	ret c
	inc a
	ld b,a
	push bc
	call rowaddr
	call pattern
	pop bc
	rlca
	rlca
	rlca
	rlca
	ld d,a
	ld a,(_gstrip)
	add a,a
	add a,a
	add a,l
	ld l,a
	ld c,l
1$:	ld (hl),e
	inc l
	ld (hl),e
	inc l
	ld (hl),e
	inc l
	ld (hl),e
	ld a,c
	add a,#128
	ld c,a
	ld l,a
	jr nc,2$
	inc h
	call z,more
2$:	ld a,e
	ld e,d
	ld d,a
	djnz 1$
	ret
; a line from _gx0,_gy to _gx1,_gy1. Flat ones are drawn from the left, steep ones from the top. b: points to go, c: rest, d: down, e: across
ends:	ld b,(hl)		; hl: _gx0 or _gy, de: the other end of it
	ld a,(de)
	ld (hl),a
	ld a,b
	ld (de),a
	ret
_line_:	push ix
	push iy
	ld a,(_gc)		; iyl, iyh: the colour for the left and the right point of a byte
	ld b,a
	and #0x0f
	.db 0xfd,0x6f		; ld iyl,a
	ld a,b
	and #0xf0
	.db 0xfd,0x67		; ld iyh,a
	ld a,(_gx0)
	ld b,a
	ld a,(_gx1)
	sub b
	jr nc,1$
	neg
1$:	ld c,a			; across
	ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	sub b
	jr nc,2$
	neg
2$:	ld b,a			; down
	cp c
	push bc
	jp nc,steep
	ld hl,#_gx0
	ld de,#_gx1
	ld a,(de)
	cp (hl)
	jr nc,3$
	call ends
	ld hl,#_gy
	ld de,#_gy1
	call ends
3$:	ld a,(_gy)
	ld b,a
	ld a,(_gy1)
	sub b			; carry: it goes up
	sbc a,a
	.db 0xdd,0x6f		; ld ixl,a
	call rowaddr
	pop de			; d: down, e: across
	ld b,e
	inc b
	ld c,e
	srl c
	ld a,(_gx0)
	srl a
	push af
	add a,l
	ld l,a
	pop af
	jr c,fright
fleft:	ld a,(hl)
	and #0xf0
	.db 0xfd,0xb5		; or iyl
	ld (hl),a
	ld a,c
	sub d
	jr nc,4$
	add a,e
	call updown
4$:	ld c,a
	dec b
	jp z,lend
fright:	ld a,(hl)
	and #0x0f
	.db 0xfd,0xb4		; or iyh
	ld (hl),a
	inc l
	ld a,c
	sub d
	jr nc,5$
	add a,e
	call updown
5$:	ld c,a
	djnz fleft
lend:	pop iy
	pop ix
	ret
updown:	push af
	.db 0xdd,0x7d		; ld a,ixl
	or a
	ld a,l
	jr nz,1$
	add a,#128
	ld l,a
	jr nc,3$
	inc h
	call z,more
3$:	pop af
	ret
1$:	sub a,#128
	ld l,a
	jr nc,3$
	dec h
	ld a,h
	cp #0xbf
	jr nz,3$
	ld h,#0xff
	ld a,(bank)
	sub a,#4
	ld (bank),a
	out (8),a
	pop af
	ret
steep:	ld hl,#_gy
	ld de,#_gy1
	ld a,(de)
	cp (hl)
	jr nc,1$
	call ends
	ld hl,#_gx0
	ld de,#_gx1
	call ends
1$:	ld a,(_gx0)
	ld b,a
	ld a,(_gx1)
	sub b			; carry: it goes to the left
	sbc a,a
	.db 0xdd,0x6f		; ld ixl,a
	call rowaddr
	pop de
	ld b,d
	inc b
	ld c,d
	srl c
	ld a,(_gx0)
	srl a
	push af
	add a,l
	ld l,a
	pop af
	jr c,sright
sleft:	ld a,(hl)
	and #0xf0
	.db 0xfd,0xb5		; or iyl
	ld (hl),a
	down
	ld a,c
	sub e
	jr c,2$
	ld c,a
	djnz sleft
	jp lend
2$:	add a,d
	ld c,a
	.db 0xdd,0x7d		; ld a,ixl
	add a,l			; to the left: the byte before
	ld l,a
	dec b
	jp z,lend
sright:	ld a,(hl)
	and #0x0f
	.db 0xfd,0xb4		; or iyh
	ld (hl),a
	down
	ld a,c
	sub e
	jr c,3$
	ld c,a
	djnz sright
	jp lend
3$:	add a,d
	ld c,a
	.db 0xdd,0x7d		; ld a,ixl
	inc a			; to the right: the next byte
	add a,l
	ld l,a
	djnz sleft
	jp lend
; a figure: _sp_h lines of _sp_n bytes from _sp_src, _sp_gap bytes to leave out after each, column _sp_c, first line _gy. Half a byte 0 = nothing there
_spr_:	push iy
	call rowaddr
	ld a,(_sp_c)
	add a,l
	ld l,a
	ld de,(_sp_src)
	ld b,#>keep
sline:	push hl
	ld a,(_sp_n)
	.db 0xfd,0x6f		; ld iyl,a
1$:	ld a,(de)
	inc de
	or a
	jr z,2$
	ld c,a
	ld a,(bc)
	and (hl)
	or c
	ld (hl),a
2$:	inc l
	.db 0xfd,0x2d		; dec iyl
	jp nz,1$
	pop hl
	ld a,(_sp_gap)
	add a,e
	ld e,a
	jr nc,3$
	inc d
3$:	down
	ld a,(_sp_h)
	dec a
	ld (_sp_h),a
	jr nz,sline
	pop iy
	ret
; void pal(u8 n, u8 line, u8 lines, u8 v) : lines 0 = all of them
_pal:	ld d,l			; a, l, then the stack
	ld e,a
	ld hl,#2
	add hl,sp
	ld b,(hl)
	inc hl
	ld c,(hl)
	ld a,#0x0d
	out (8),a
	ld a,e
	add a,#0xf0
	ld h,a
	ld l,d
1$:	ld (hl),c
	inc l
	djnz 1$
	pop hl			; the called one tidies up
	pop af
	jp (hl)
; u16 pixels(void) : a number from the picture that was drawn last
_pixels: ld hl,#_base
	ld a,(hl)
	push af
	xor #8
	ld (hl),a
	xor a
	ld (_gy),a
	ld de,#0
1$:	push de
	call rowaddr
	pop de
	ld b,#80
2$:	ex de,hl		; hl = hl turned by one to the left + the byte
	add hl,hl
	ld a,l
	adc a,#0
	ld l,a
	ex de,hl
	ld a,(hl)
	inc l
	add a,e
	ld e,a
	jr nc,3$
	inc d
3$:	djnz 2$
	ld a,(_gy)
	inc a
	ld (_gy),a
	cp #PH
	jr nz,1$
	pop af
	ld (_base),a
	ret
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
