; small80.s : the parts of small.c that draw, for a Z80. 64 blocks a line, 8 bytes; no ix, iy, second registers: the ZX81 needs them for its picture
	.module small80
	.include "small.inc"	; CELLS: 64 bytes at a multiple of 64
	.globl _buf,_fx0,_fx1,_fy0,_fy1,_fpat,_fill,_line_,_eight,_column,_march,_fsrc,_mlx,_mly,_mx,_my,_lx0,_ly0,_lx1,_ly1
	.area _DATA
_fsrc:	.ds 2
_mlx:	.ds 2
_mly:	.ds 2
_mx:	.ds 2
_my:	.ds 2
_lx0:	.ds 1
_ly0:	.ds 1
_lx1:	.ds 1
_ly1:	.ds 1
pa:	.ds 1		; pattern of this line and of the next one
pb:	.ds 1
ml:	.ds 1
mr:	.ds 1
wide:	.ds 1
rows:	.ds 1
da:	.ds 1
db:	.ds 1
up:	.ds 2
	.area _CODE
; hl = first byte of line a
where:	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	ld bc,#_buf
	add hl,bc
	ret
; two bits of a (1: odd places, 2: even ones) make a byte
two:	and #3
	ld b,#0
	rra
	jr nc,1$
	ld b,#0xaa
1$:	rra
	ld a,b
	ret nc
	or #0x55
	ret
; pa and pb for the lines from _fy0 on
pats:	ld a,(_fpat)
	call two
	ld (pa),a
	ld a,(_fpat)
	rra
	rra
	call two
	ld (pb),a
	ld a,(_fy0)
	rra
	ret nc
	ld hl,(pa)
	ld a,l
	ld l,h
	ld h,a
	ld (pa),hl
	ret
_fill:	call pats
	ld a,(_fx0)
	and #7
	ld b,a
	ld a,#0xff
	jr z,2$
1$:	srl a
	djnz 1$
2$:	ld (ml),a
	ld a,(_fx1)
	and #7
	ld b,a
	ld a,#0x80
	jr z,4$
3$:	sra a
	djnz 3$
4$:	ld (mr),a
	ld a,(_fy1)
	ld hl,#_fy0
	sub (hl)
	inc a
	ld (rows),a
	ld a,(hl)
	call where
	ld a,(_fx0)
	rrca
	rrca
	rrca
	and #7
	ld e,a
	ld d,#0
	add hl,de
	ld a,(_fx1)
	rrca
	rrca
	rrca
	and #7
	sub e
	jr nz,far
	ld a,(ml)		; all in one byte
	ld b,a
	ld a,(mr)
	and b
	ld b,a
	ld de,(pa)
	ld a,(rows)
	ld c,a
5$:	ld a,(hl)
	xor e
	and b
	xor (hl)		; the pattern where b is set, else what was there
	ld (hl),a
	ld a,e
	ld e,d
	ld d,a
	ld a,l
	add a,#8
	ld l,a
	jr nc,6$
	inc h
6$:	dec c
	jp nz,5$
	ret
far:	ld (wide),a
	ld c,a
	ld a,#8
	sub c
	ld (up),a		; from the last byte to the next line
	ld de,(pa)
7$:	ld a,(ml)
	ld b,a
	ld a,(hl)
	xor e
	and b
	xor (hl)
	ld (hl),a
	inc hl
	ld a,(wide)
	dec a
	jr z,9$
	ld b,a
8$:	ld (hl),e
	inc hl
	djnz 8$
9$:	ld a,(mr)
	ld b,a
	ld a,(hl)
	xor e
	and b
	xor (hl)
	ld (hl),a
	ld a,e
	ld e,d
	ld d,a
	ld a,(up)
	ld c,a
	ld b,#0
	add hl,bc
	ld a,(rows)
	dec a
	ld (rows),a
	jp nz,7$
	ret
; a strip two points wide
_column: call pats
	ld a,(_fy1)
	ld hl,#_fy0
	sub (hl)
	inc a
	ld (rows),a
	ld a,(hl)
	call where
	ld a,(_fx0)
	ld b,a
	rrca
	rrca
	rrca
	and #7
	ld e,a
	ld d,#0
	add hl,de
	ld a,b
	and #6
	ld b,a
	ld a,#0xc0
	jr z,2$
1$:	rrca
	djnz 1$
2$:	ld b,a
	ld de,(pa)
	and e
	ld e,a
	ld a,b
	and d
	ld d,a
	ld a,(rows)
	ld bc,#8
3$:	push af
	ld a,(hl)
	or e
	ld (hl),a
	add hl,bc
	pop af
	dec a
	ret z
	push af
	ld a,(hl)
	or d
	ld (hl),a
	add hl,bc
	pop af
	dec a
	jp nz,3$
	ret
; eight lines of eight blocks from _fsrc at _fx0, _fy0
_eight:	ld a,(_fy0)
	call where
	ld a,(_fx0)
	ld b,a
	rrca
	rrca
	rrca
	and #7
	ld e,a
	ld d,#0
	add hl,de
	ld a,b
	and #7
	ld de,(_fsrc)
	jr z,flush
	ld (wide),a
	ld b,#8
1$:	push bc
	ld a,(wide)
	ld b,a
	ld a,(de)
	inc de
	ld c,#0
2$:	srl a
	rr c
	djnz 2$
	or (hl)
	ld (hl),a
	inc hl
	ld a,(hl)
	or c
	ld (hl),a
	ld c,#7
	add hl,bc
	pop bc
	djnz 1$
	ret
flush:	ld c,#8
3$:	ld a,(de)
	inc de
	or (hl)
	ld (hl),a
	push de
	ld de,#8
	add hl,de
	pop de
	dec c
	jr nz,3$
	ret
; u8 march(void): steps to the next wall, FAR at most
_march:	ld hl,(_mlx)
	ld (d1+1),hl
	ld (d1a+1),hl
	ld (d1b+1),hl
	ld (d1c+1),hl
	ld hl,(_mly)
	ld (d2+1),hl
	ld (d2a+1),hl
	ld (d2b+1),hl
	ld (d2c+1),hl
	ld a,#30		; times four steps
	ld (rows),a
	ld de,(_my)
	ld hl,(_mx)
	.macro go l1,l2,hit
l1:	ld bc,#0
	add hl,bc
	ex de,hl
l2:	ld bc,#0
	add hl,bc
	ex de,hl
	ld a,d
	add a,a
	add a,a
	add a,a
	xor h
	and #0x38
	xor h
	and #0x3f
	.if <CELLS
	or #<CELLS
	.endif
	ld c,a
	ld b,#>CELLS
	ld a,(bc)
	or a
	jr nz,hit
	.endm
next:	go d1,d2,h1
	go d1a,d2a,h2
	go d1b,d2b,h3
	go d1c,d2c,h4
	ld a,(rows)
	dec a
	ld (rows),a
	jp nz,next
	inc a
	ld (rows),a
h4:	ld c,#4
	jr h0
h3:	ld c,#3
	jr h0
h2:	ld c,#2
	jr h0
h1:	ld c,#1
h0:	ld (_mx),hl
	ld (_my),de
	ld a,#30
	ld hl,#rows
	sub (hl)
	add a,a
	add a,a
	add a,c
	ld l,a
	ret
; a line of set points
_line_:	ld hl,(_lx0)		; l = x, h = y
	ld de,(_lx1)
	ld a,d			; outside?
	cp #LINES
	jr nc,1$
	ld a,h
	cp #LINES
	jr nc,1$
	ld a,e
	or l
	cp #64
1$:	ld a,#0
	jr c,2$
	inc a
2$:	ld (wide),a		; 1: look at each point
	ld a,e			; from left to right, with signs
	xor #0x80
	ld b,a
	ld a,l
	xor #0x80
	cp b
	jr c,3$
	ex de,hl
3$:	ld a,e
	sub l
	ld (da),a
	ld c,#8			; up or down
	ld b,#0
	ld a,h
	xor #0x80
	ld (db),a
	ld a,d
	xor #0x80
	push hl
	ld hl,#db
	sub (hl)
	pop hl
	jr nc,4$
	neg
	ld bc,#-8
4$:	ld (db),a
	ld e,a			; e = height
	ld a,c
	ld (u1+1),a
	ld (u2+1),a
	ld (u3+1),a
	ld (u4+1),a
	ld a,b
	ld (v1+1),a
	ld (v2+1),a
	ld (v3+1),a
	ld (v4+1),a
	and #0xfe
	inc a			; 1 or -1
	ld (w1+1),a
	ld (w2+1),a
	push hl
	ld d,l			; d = x
	ld a,h
	ld (pa),a		; y
	ld l,h
	ld h,#0
	bit 7,l
	jr z,5$
	dec h
5$:	add hl,hl
	add hl,hl
	add hl,hl
	ld bc,#_buf
	add hl,bc
	ld a,d
	sra a
	sra a
	sra a
	ld c,a
	rla
	sbc a,a
	ld b,a
	add hl,bc
	ld a,d
	and #7
	ld b,a
	ld c,#0x80
	jr z,7$
6$:	srl c
	djnz 6$
7$:	pop af			; (only off the stack)
	ld a,(da)
	cp e
	jr c,tall
	ld (x1+1),a
	ld (x2+1),a
	ld b,a
	inc b
	ld a,e
	ld (y1+1),a
	ld (y2+1),a
	ld a,(da)
	srl a
	ld e,a
	ld a,(wide)
	or a
	jr nz,flatc
flat:	ld a,c
	or (hl)
	ld (hl),a
	rrc c
	jr nc,flat1
	inc hl
flat1:	ld a,e
y1:	sub #0
	jr nc,flat2
x1:	add a,#0
	ld e,a
	ld a,l
u1:	add a,#8
	ld l,a
	ld a,h
v1:	adc a,#0
	ld h,a
	djnz flat
	ret
flat2:	ld e,a
	djnz flat
	ret
tall:	ld a,e
	ld (y3+1),a
	ld (y4+1),a
	ld b,a
	inc b
	ld a,(da)
	ld (x3+1),a
	ld (x4+1),a
	srl e
	ld a,(wide)
	or a
	jr nz,tallc
high:	ld a,c
	or (hl)
	ld (hl),a
	ld a,l
u3:	add a,#8
	ld l,a
	ld a,h
v3:	adc a,#0
	ld h,a
	ld a,e
x3:	sub #0
	jr nc,high1
y3:	add a,#0
	rrc c
	jr nc,high1
	inc hl
high1:	ld e,a
	djnz high
	ret
flatc:	call seen
	inc d
	rrc c
	jr nc,flatc1
	inc hl
flatc1:	ld a,e
y2:	sub #0
	jr nc,flatc2
x2:	add a,#0
	ld e,a
	ld a,(pa)
w1:	add a,#1
	ld (pa),a
	ld a,l
u2:	add a,#8
	ld l,a
	ld a,h
v2:	adc a,#0
	ld h,a
	djnz flatc
	ret
flatc2:	ld e,a
	djnz flatc
	ret
tallc:	call seen
	ld a,(pa)
w2:	add a,#1
	ld (pa),a
	ld a,l
u4:	add a,#8
	ld l,a
	ld a,h
v4:	adc a,#0
	ld h,a
	ld a,e
x4:	sub #0
	jr nc,tallc1
y4:	add a,#0
	inc d
	rrc c
	jr nc,tallc1
	inc hl
tallc1:	ld e,a
	djnz tallc
	ret
seen:	ld a,d
	cp #64
	ret nc
	ld a,(pa)
	cp #LINES
	ret nc
	ld a,c
	or (hl)
	ld (hl),a
	ret
