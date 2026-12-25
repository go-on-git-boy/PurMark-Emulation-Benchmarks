; draw80.asm : drawing for small.c on the 8080. 64 blocks wide, HIGH_ blocks high, 8 bytes a line. buf starts at a page
	SECTION code_compiler
	PUBLIC _put_,_rect_,_line_,_draw_,_march_,_clear_
	EXTERN _buf,_ml,_mz
	IFDEF ASKS		; computers without an interrupt look at their clock here
	EXTERN _poll
	ENDIF
	MACRO ask
	IFDEF ASKS
	call _poll
	ENDIF
	ENDM
; HL = place of line A (0 to 63)
	MACRO place
	ld l,a
	ld h,0
	add hl,hl
	add hl,hl
	add hl,hl
	ld a,h
	add a,_buf/256
	ld h,a
	ENDM
_put_:	ld a,(_rx0)
	cp 64
	ret nc
	ld c,a
	ld a,(_ry0)
	cp HIGH_
	ret nc
	place
	ld a,c
	rrca
	rrca
	rrca
	and 7
	or l
	ld l,a
	ld a,c
	and 7
	add a,BITS%256
	ld e,a
	ld d,BITS/256
	ld a,(de)
	or (hl)
	ld (hl),a
	ret
; a square from rx0,ry0 to rx1,ry1 with the pattern rp: bits 0, 1 = right, left point of the even lines, 2, 3 = of the odd lines
_rect_:	ask
	ld hl,_ry0
	ld a,(hl)
	or a
	jp p,r1
	ld (hl),0
r1:	ld hl,_ry1
	ld a,(hl)
	or a
	ret m
	cp HIGH_
	jp c,r2
	ld (hl),HIGH_-1
r2:	ld hl,_rx0
	ld a,(hl)
	or a
	jp p,r3
	ld (hl),0
r3:	ld hl,_rx1
	ld a,(hl)
	or a
	ret m
	cp 64
	jp c,r4
	ld (hl),63
r4:	ld a,(_rx0)
	ld b,a			; b = left
	ld a,(hl)
	ld c,a			; c = right
	cp b
	ret c
	ld a,(_ry0)
	ld e,a
	ld a,(_ry1)
	sub e
	ret c
	inc a
	ld (rows),a
	ld a,(_rp)		; the pattern of the first line in d, of the other lines in the change
	ld d,a
	add a,a
	add a,a
	add a,a
	add a,a
	or d
	ld d,a
	ld a,e
	rrca
	ld a,d
	jp nc,r5
	rrca
	rrca
	ld d,a
r5:	ld a,d
	and 3
	add a,PATS%256
	ld l,a
	ld h,PATS/256
	ld a,(hl)
	ld (first+1),a
	ld a,d
	rrca
	rrca
	and 3
	add a,PATS%256
	ld l,a
	ld a,(first+1)
	xor (hl)
	ld (chan+1),a
	ld a,b			; the masks
	and 7
	add a,LEFTS%256
	ld l,a
	ld d,(hl)
	ld a,c
	and 7
	add a,RIGHTS%256
	ld l,a
	ld h,(hl)
	ld a,b
	rrca
	rrca
	rrca
	and 7
	ld b,a
	ld a,c
	rrca
	rrca
	rrca
	and 7
	sub b
	ld c,a			; c = bytes to the right
	jp z,one
	ld a,d
	ld (lm+1),a
	ld a,h
	ld (rm+1),a
	ld a,c
	ld (cnt+1),a
	ld a,8
	sub c
	ld (nxt+1),a
	ld a,e
	place
	ld a,l
	or b
	ld l,a
first:	ld e,0
row:	ld a,(hl)
	xor e
lm:	and 0
	xor (hl)
	ld (hl),a
cnt:	ld b,0
	dec b
	jp z,r7
r6:	inc hl
	ld (hl),e
	dec b
	jp nz,r6
r7:	inc hl
	ld a,(hl)
	xor e
rm:	and 0
	xor (hl)
	ld (hl),a
	ld a,(rows)
	dec a
	ret z
	ld (rows),a
	ld a,e
chan:	xor 0
	ld e,a
nxt:	ld bc,0
	add hl,bc
	jp row
one:	ld a,d
	and h
	ld (om+1),a
	ld a,e
	place
	ld a,l
	or b
	ld l,a
	ld a,(rows)
	ld d,a
	ld a,(chan+1)
	ld (och+1),a
	ld a,(first+1)
	ld e,a
	ld bc,8
o1:	ld a,(hl)
	xor e
om:	and 0
	xor (hl)
	ld (hl),a
	add hl,bc
	ld a,e
och:	xor 0
	ld e,a
	dec d
	jp nz,o1
	ret
; a line from rx0,ry0 to rx1,ry1. b = x, c = y, de = the error; the place and the bit go along, points outside are left out
_line_:	ask
	ld a,(_rx0)
	ld b,a
	rla
	sbc a,a
	ld d,a
	ld a,(_rx1)
	ld (endx+1),a
	ld l,a
	rla
	sbc a,a
	ld h,a
	ld a,l			; dx = rx1 - rx0
	sub b
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp m,l1
	ld a,+(goright%256)
	ld (sx+1),a
	ld a,goright/256
	ld (sx+2),a
	jp l2
l1:	call minus
	ld a,+(goleft%256)
	ld (sx+1),a
	ld a,goleft/256
	ld (sx+2),a
l2:	ld (dx+1),hl
	call minus
	ld (ndx+1),hl
	ld a,(_ry0)
	ld c,a
	rla
	sbc a,a
	ld d,a
	ld a,(_ry1)
	ld (endy+1),a
	ld l,a
	rla
	sbc a,a
	ld h,a
	ld a,l
	sub c
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp m,l3
	ld a,0x0c		; inc c
	ld (sy),a
	ex de,hl
	ld hl,8
	ld (sy8+1),hl
	ex de,hl
	jp l4
l3:	call minus
	ld a,0x0d		; dec c
	ld (sy),a
	ex de,hl
	ld hl,-8
	ld (sy8+1),hl
	ex de,hl
l4:	ld (dy+1),hl
	call minus
	ld (ndy+1),hl
	ex de,hl
	ld hl,(dx+1)
	add hl,de		; e = dx - dy
	ex de,hl
	ld a,c			; the place of the first point, also outside
	ld l,a
	rla
	sbc a,a
	ld h,a
	add hl,hl
	add hl,hl
	add hl,hl
	push de
	ld de,_buf
	add hl,de
	ld a,b
	rlca			; x / 8, x is -128 to 127
	sbc a,a
	ld d,a
	ld a,b
	rrca
	rrca
	rrca
	and 31
	ld e,a
	ld a,d
	and 0xe0
	or e
	ld e,a
	add hl,de
	ld (at+1),hl
	pop de
	ld a,b
	and 7
	add a,BITS%256
	ld l,a
	ld h,BITS/256
	ld a,(hl)
	ld (bitt+1),a
point:	ld a,b
	cp 64
	jp nc,l5
	ld a,c
	cp HIGH_
	jp nc,l5
at:	ld hl,0
bitt:	ld a,0
	or (hl)
	ld (hl),a
l5:	ld a,b
endx:	cp 0
	jp nz,l6
	ld a,c
endy:	cp 0
	ret z
l6:
	IFDEF ASKMORE		; also within a line
	ld a,b
	xor c
	and 7
	jp nz,l8
	call _poll
l8:
	ENDIF
	ld h,d			; hl = 2 e
	ld l,e
	add hl,hl
	push hl
	push bc
dy:	ld bc,0
	add hl,bc		; 2 e + dy > 0
	pop bc
	ld a,h
	or a
	jp m,l7
	or l
	jp z,l7
ndy:	ld hl,0
	add hl,de
	ex de,hl
sx:	jp goright
goright: inc b
	ld a,(bitt+1)
	rrca
	ld (bitt+1),a
	jp nc,l7
	ld hl,(at+1)
	inc hl
	ld (at+1),hl
	jp l7
goleft:	dec b
	ld a,(bitt+1)
	rlca
	ld (bitt+1),a
	jp nc,l7
	ld hl,(at+1)
	dec hl
	ld (at+1),hl
l7:	pop hl
	push bc
ndx:	ld bc,0
	add hl,bc		; 2 e - dx < 0
	pop bc
	ld a,h
	or a
	jp p,point
dx:	ld hl,0
	add hl,de
	ex de,hl
sy:	inc c
	push de
	ld hl,(at+1)
sy8:	ld de,8
	add hl,de
	ld (at+1),hl
	pop de
	jp point
minus:	ld a,l
	cpl
	ld l,a
	ld a,h
	cpl
	ld h,a
	inc hl
	ret
; the picture pp of 8 by 8 points as large as ps blocks, middle at rx0, feet at ry0
_draw_:	ask
	ld a,(_ps)
	ld (left),a
	ld e,a
	or a
	rra
	ld d,a
	ld a,(_rx0)
	sub d
	ld (dx0+1),a
	ld a,(_ry0)
	sub e
	ld (yy),a
	ld d,0
	ld hl,0			; how far one block goes in the picture, 256 = one point: hl = 2048 / size, 12 bits, remainder in d
	ld a,12
	ld (rows),a
	ld b,0x80		; bc = 0x8000 = 2048 * 16
	ld c,0
d1:	add hl,hl
	ld a,c
	rla
	ld c,a
	ld a,b
	rla
	ld b,a
	ld a,d
	rla
	ld d,a
	sub e
	jp c,d2
	ld d,a
	inc hl
d2:	ld a,(rows)
	dec a
	ld (rows),a
	jp nz,d1
	ld (step1+1),hl
	ld (step2+1),hl
	ld a,255
	ld (last),a
	ld hl,0
	ld (ff),hl
drow:	ask
	ld a,(ff+1)
	ld hl,last
	cp (hl)
	jp z,same
	ld (hl),a		; a new line of the picture: as points in the 8 bytes LINE_
	ld hl,(_pp)
	add a,l
	ld l,a
	ld a,h
	adc a,0
	ld h,a
	ld a,(hl)
	ld (bits),a
	xor a
	ld hl,LINE_
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	ld (hl),a
	ld a,(_ps)
	ld b,a
dx0:	ld c,0
	ld hl,0
	ld a,(bits)
	ld e,a
d3:	ld a,e
	or a
	jp z,same		; no more points to the right
	jp p,d4
	ld a,c
	cp 64
	jp nc,d4
	push hl
	push de
	and 7
	add a,BITS%256
	ld l,a
	ld h,BITS/256
	ld d,(hl)
	ld a,c
	rrca
	rrca
	rrca
	and 7
	add a,LINE_%256
	ld l,a
	ld h,LINE_/256
	ld a,(hl)
	or d
	ld (hl),a
	pop de
	pop hl
d4:	inc c
	push de
step1:	ld de,0
	add hl,de
	pop de
	ld a,h
	or a
	jp z,d6
d5:	ld a,e
	add a,a
	ld e,a
	dec h
	jp nz,d5
d6:	dec b
	jp nz,d3
same:	ld a,(yy)
	cp HIGH_
	jp nc,d8
	place
	ld de,LINE_
	ld b,8
d7:	ld a,(de)
	or (hl)
	ld (hl),a
	inc hl
	inc e
	dec b
	jp nz,d7
d8:	ld hl,(ff)
step2:	ld de,0
	add hl,de
	ld (ff),hl
	ld hl,yy
	inc (hl)
	ld hl,left
	dec (hl)
	jp nz,drow
	ret
; from mx,my in steps of ml,mz to a wall, 60 steps at most
_march_:	ask
 ld hl,(_mz)
	ld (mzz+1),hl
	ld hl,(_ml)
	ld (mll+1),hl
	xor a
	ld (_mn),a
	ld hl,(_my)
	ex de,hl
	ld hl,(_mx)
m1:
mll:	ld bc,0
	add hl,bc		; x
	ld a,h
	ex de,hl
mzz:	ld bc,0
	add hl,bc		; y
	and 7
	ld c,a
	ld a,h
	and 7
	add a,a
	add a,a
	add a,a
	or c
	add a,CELLS%256
	ld c,a
	ld b,CELLS/256
	ex de,hl
	ld a,(_mn)
	inc a
	ld (_mn),a
	cp 60
	jp z,m2
	IFDEF ASKMORE
	and 15
	call z,_poll
	ENDIF
	ld a,(bc)
	or a
	jp z,m1
m2:	ld (_mx),hl
	ex de,hl
	ld (_my),hl
	ret
_clear_:	ask
 di
	ld hl,0
	add hl,sp
	ld (sps+1),hl
	ld hl,_buf+(HIGH_+3)/4*32
	ld sp,hl
	ld hl,0
	ld b,(HIGH_+3)/4
c1:	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	push hl
	dec b
	jp nz,c1
sps:	ld sp,0
IFDEF IRQ
	ei
ENDIF
	ret
	SECTION tables_page
	ALIGN 256
BITS:	defb 128,64,32,16,8,4,2,1
LEFTS:	defb 255,127,63,31,15,7,3,1
RIGHTS:	defb 128,192,224,240,248,252,254,255
PATS:	defb 0,0xaa,0x55,255
	defs 4
CELLS:	defb 1,0,0,0,1,0,0,0
	defb 0,0,0,0,0,0,1,0
	defb 0,0,1,0,0,0,0,0
	defb 1,0,0,0,1,1,0,0
	defb 0,0,0,0,0,0,0,0
	defb 0,1,1,0,0,0,1,0
	defb 0,0,0,0,1,0,0,0
	defb 0,1,0,0,0,0,0,0
LINE_:	defs 8
	SECTION bss_compiler
	PUBLIC _rx0,_rx1,_ry0,_ry1,_rp,_ps,_pp,_mx,_my,_ml,_mz,_mn
_rx0:	defs 1
_rx1:	defs 1
_ry0:	defs 1
_ry1:	defs 1
_rp:	defs 1
_ps:	defs 1
_pp:	defs 2
_mx:	defs 2
_my:	defs 2
_ml:	defs 2
_mz:	defs 2
_mn:	defs 1
rows:	defs 1
left:	defs 1
yy:	defs 1
last:	defs 1
bits:	defs 1
ff:	defs 2
