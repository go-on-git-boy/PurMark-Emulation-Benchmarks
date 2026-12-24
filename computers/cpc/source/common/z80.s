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
_row:	call rowaddr		; a line begins at a multiple of its length, l never runs over inside it
	call pattern
	.if SMALL
	ld b,#STRIDE
1$:	ld (hl),a
	inc hl
	djnz 1$
	.else
	.rept STRIDE-1
	ld (hl),a
	inc l
	.endm
	ld (hl),a
	.endif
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
	srl a
	jr nc,1$
	ld (hl),c		; an odd one first
	add hl,de
	ret z
	push af
	ld a,c
	ld c,b
	ld b,a
	pop af
1$:	srl a
	jr nc,3$
	ld (hl),c
	add hl,de
	ld (hl),b
	add hl,de
	jr z,4$
3$:	jr z,4$
2$:	ld (hl),c
	add hl,de
	ld (hl),b
	add hl,de
	ld (hl),c
	add hl,de
	ld (hl),b
	add hl,de
	dec a
	jp nz,2$
4$:	ret
	.endif
; a white line from _gx0,_gy to _gx1,_gy1 (both already in the picture)
_line_:	ld a,(_gx1)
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
	jp nc,steep
	ld a,b
	srl a
	inc b
	jp flat
	.macro FLAT n,m
	.globl fl_'n
fl_'n:	set #n,(hl)
	sub d
	jr c,fd_'n
fc_'n:	djnz fl_'m
	ret
	.endm
	.macro FDOWN n
fd_'n:	add a,e
	push de
	exx
	push de
	exx
	pop de
	add hl,de
	pop de
	jp fc_'n
	.endm
	FLAT 7,6
	FLAT 6,5
	FLAT 5,4
	FLAT 4,3
	FLAT 3,2
	FLAT 2,1
	FLAT 1,0
fl_0:	set #0,(hl)
	inc hl
	sub d
	jr c,fd_0
fc_0:	dec b
	jp nz,fl_7
	ret
	FDOWN 7
	FDOWN 6
	FDOWN 5
	FDOWN 4
	FDOWN 3
	FDOWN 2
	FDOWN 1
	FDOWN 0
flat:	bit 0,c			; begin at the right one of the eight
	jp nz,fl_0
	bit 1,c
	jp nz,fl_1
	bit 2,c
	jp nz,fl_2
	bit 3,c
	jp nz,fl_3
	bit 4,c
	jp nz,fl_4
	bit 5,c
	jp nz,fl_5
	bit 6,c
	jp nz,fl_6
	jp fl_7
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
; a figure: _sp_h lines of _sp_w bytes from _sp_src, moved to the right by _sp_s, first column _sp_c (with a sign), first line _gy.
; Two bytes for eight points: where it covers, and where it covers with black. Memory = (memory or first) xor second.
; The 14 pages from SHIFT on, made by shifts(): for every way 1 to 7 to the right the byte moved, then what falls over into the next byte
	.globl _shifts
_shifts: ld de,#SHIFT*256
	ld b,#1			; the way
1$:	push bc
	push de
2$:	push bc
	ld h,e
	ld l,#0
3$:	srl h
	rr l
	djnz 3$
	ld a,h
	ld (de),a
	inc d
	ld a,l
	ld (de),a
	dec d
	pop bc
	inc e
	jr nz,2$
	pop de
	pop bc
	inc d
	inc d
	inc b
	ld a,b
	cp #8
	jr nz,1$
	ret
_spr_:	push ix
	call rowaddr
	ld a,(_sp_c)
	ld e,a
	rlca
	sbc a,a
	ld d,a
	add hl,de
	ex de,hl		; de: first byte, perhaps left of the picture
	ld hl,(_sp_src)
	ld a,(_sp_h)
	.db 0xdd,0x67	; ld ixh,a
	ld a,(_sp_w)
	.db 0xdd,0x6f	; ld ixl,a
	ld b,a
	ld a,#STRIDE
	sub b
	ld c,a			; from the end of a line to the next one
	ld a,(_sp_s)
	or a
	jr z,1$
	add a,a
	add a,#SHIFT-2
	exx
	ld h,a
	exx
	ld a,(_sp_c)
	cp #STRIDE
	jp nc,cutspr
	.db 0xdd,0x85	; add a,ixl
	cp #STRIDE
	jp nc,cutspr
	jp sline
1$:	ld a,(_sp_c)		; no shift
	cp #STRIDE
	jp nc,cut0
	.db 0xdd,0x85	; add a,ixl
	cp #STRIDE+1
	jp nc,cut0
2$:	look_at_the_clock
	.db 0xdd,0x45	; ld b,ixl
3$:	ld a,(de)
	or (hl)
	inc hl
	xor (hl)
	inc hl
	ld (de),a
	inc de
	djnz 3$
	ld a,e
	add a,c
	ld e,a
	jr nc,4$
	inc d
4$:	.db 0xdd,0x25	; dec ixh
	jr nz,2$
	pop ix
	ret
sline:	look_at_the_clock
	.db 0xdd,0x45	; ld b,ixl
sbyte:	ld a,(hl)
	inc hl
	or a
	jr z,snone
	exx
	ld l,a
	ld b,(hl)
	inc h
	ld c,(hl)
	exx
	ld a,(hl)
	inc hl
	exx
	ld l,a
	ld e,(hl)
	dec h
	ld d,(hl)
	exx
	ld a,(de)
	exx
	or b
	xor d
	exx
	ld (de),a
	inc de
	ld a,(de)
	exx
	or c
	xor e
	exx
	ld (de),a
	djnz sbyte
	jr snext
snone:	inc hl
	inc de
	djnz sbyte
snext:	ld a,e
	add a,c
	ld e,a
	jr nc,1$
	inc d
1$:	.db 0xdd,0x25	; dec ixh
	jr nz,sline
	pop ix
	ret
; the same for figures that are partly beside the picture: every byte asks for its column
cut0:	exx
	ld h,#0
	exx
cutspr:	look_at_the_clock
	.db 0xdd,0x45	; ld b,ixl
	ld a,(_sp_c)
	ld (keepl),a
1$:	exx
	ld a,h
	exx
	or a
	jr nz,2$
	ld a,(hl)
	inc hl
	exx
	ld b,a
	ld c,#0
	exx
	ld a,(hl)
	inc hl
	exx
	ld d,a
	ld e,#0
	exx
	jr 3$
2$:	ld a,(hl)
	inc hl
	exx
	ld l,a
	ld b,(hl)
	inc h
	ld c,(hl)
	exx
	ld a,(hl)
	inc hl
	exx
	ld l,a
	ld e,(hl)
	dec h
	ld d,(hl)
	exx
3$:	ld a,(keepl)
	cp #STRIDE
	jr nc,4$
	ld a,(de)
	exx
	or b
	xor d
	exx
	ld (de),a
4$:	inc de
	ld a,(keepl)
	inc a
	ld (keepl),a
	cp #STRIDE
	jr nc,5$
	ld a,(de)
	exx
	or c
	xor e
	exx
	ld (de),a
5$:	djnz 1$
	ld a,e
	add a,c
	ld e,a
	jr nc,6$
	inc d
6$:	.db 0xdd,0x25	; dec ixh
	jr nz,cutspr
	pop ix
	ret
	.if SHIFTED
; the men, already moved for each of the eight places, three bytes a line. hl: from, de: to, a: lines
	.globl _men_
_men_:	ld b,a
	ld c,#STRIDE-2
1$:	look_at_the_clock
	.rept 2
	ld a,(de)
	or (hl)
	inc hl
	xor (hl)
	inc hl
	ld (de),a
	inc de
	.endm
	ld a,(de)
	or (hl)
	inc hl
	xor (hl)
	inc hl
	ld (de),a
	ld a,e
	add a,c
	ld e,a
	jr nc,2$
	inc d
2$:	djnz 1$
	ret
	.endif
; void wipe(u8* end, u16 pages): so many times 256 bytes in front of end become 0. The lowest 256 go the slow way: an interrupt puts its things below the place that is being cleared
	.globl _wipe
_wipe:	ld b,e
	dec b
	jr z,3$
	ld (wsp),sp
	ld sp,hl
	ld hl,#0
1$:	ld c,#16
2$:	.rept 8
	push hl
	.endm
	dec c
	jp nz,2$
	.if POLL
	ld (wat),sp
	ld sp,(wsp)
	call _poll
	ld sp,(wat)
	.endif
	djnz 1$
	ld (wat),sp
	ld sp,(wsp)
	ld hl,(wat)
3$:	dec hl
	ld d,h
	ld e,l
	dec de
	ld (hl),#0
	ld bc,#255
	lddr
	ret
	.area _DATA
wsp:	.ds 2
wat:	.ds 2
	.area _CODE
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
