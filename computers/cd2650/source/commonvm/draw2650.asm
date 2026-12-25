; draw2650.asm : drawing for small.c on the Signetics 2650. 64 blocks wide, 8 bytes a line. The names are those of draw80.h
f.clear_:	LODI,R0	v.buf/256
	STRA,R0	ad
	LODI,R3	0
	LODI,R1	0
	STRA,R3	ad+1
	LODI,R0	0
k1:	STRA,R0	*ad,R3
	BIRR,R3	k1
	LODI,R2	v.buf/256+1
	STRA,R2	ad
	LODI,R3	HIGH_*8-256
k2:	STRA,R0	*ad,R3,-
	IORI,R3	0
	BCFR,EQ	k2
	RETC,UN
f.put_:	LODA,R1	v.rx0
	COMI,R1	63
	RETC,GT
	LODA,R3	v.ry0
	COMI,R3	HIGH_-1
	RETC,GT
; one block, R1 across and R3 down. R1, R2 and R3 stay
pt:	LODA,R0	rowh,R3
	STRA,R0	ad
	LODA,R0	rowl,R3
	STRA,R0	ad+1
	LODA,R0	x8,R1
	IORA,R0	ad+1
	STRA,R0	ad+1
	LODA,R0	bt,R1
	IORA,R0	*ad
	STRA,R0	*ad
	RETC,UN
ad:	DW	0
; a line, both ends inside of the picture
f.linef:	LODA,R0	v.rx1
	LODI,R1	1
	PPSL	C
	SUBA,R0	v.rx0
	BCFR,LT	n1
	EORI,R0	255		; to the left
	CPSL	C
	ADDI,R0	1
	LODI,R1	255
n1:	STRA,R0	ldx
	STRA,R1	lsa
	LODA,R0	v.ry1
	LODI,R1	1
	PPSL	C
	SUBA,R0	v.ry0
	BCFR,LT	n2
	EORI,R0	255
	CPSL	C
	ADDI,R0	1
	LODI,R1	255
n2:	STRA,R0	ldy
	STRA,R1	lsb
	EORI,R0	255		; -dy, turned so that it can be compared without sign
	CPSL	C
	ADDI,R0	1
	EORI,R0	0x80
	STRA,R0	lny
	LODA,R0	ldx
	EORI,R0	0x80
	STRA,R0	lbx
	LODA,R2	ldx
	PPSL	C
	SUBA,R2	ldy
	LODA,R1	v.rx0
	LODA,R3	v.ry0
n3:	LODA,R0	rowh,R3
	STRA,R0	ad
	LODA,R0	rowl,R3
	STRA,R0	ad+1
	LODA,R0	x8,R1
	IORA,R0	ad+1
	STRA,R0	ad+1
	LODA,R0	bt,R1
	IORA,R0	*ad
	STRA,R0	*ad
	COMA,R1	v.rx1
	BCFR,EQ	n4
	COMA,R3	v.ry1
	RETC,EQ
n4:	LODZ	R2
	CPSL	C
	RRL,R0
	EORI,R0	0x80
	STRA,R0	lf
	COMA,R0	lny
	BCFR,GT	n5
	PPSL	C
	SUBA,R2	ldy
	CPSL	C
	ADDA,R1	lsa
	LODA,R0	lf
n5:	COMA,R0	lbx
	BCFA,LT	n3
	CPSL	C
	ADDA,R2	ldx
	CPSL	C
	ADDA,R3	lsb
	BCTA,UN	n3
ldx:	DS	1
ldy:	DS	1
lsa:	DS	1
lsb:	DS	1
lny:	DS	1
lbx:	DS	1
lf:	DS	1
; a rectangle with a pattern of two by two
f.rect_:	LODA,R1	v.ry0
	BCFR,LT	r1
	LODI,R1	0
r1:	LODA,R2	v.ry1
	RETC,LT
	COMI,R2	HIGH_-1
	BCFR,GT	r2
	LODI,R2	HIGH_-1
r2:	STRA,R1	ry
	LODZ	R2
	PPSL	C
	SUBZ	R1
	RETC,LT
	CPSL	C
	ADDI,R0	1
	STRA,R0	rn		; so many lines
	LODA,R1	v.rx0
	BCFR,LT	r3
	LODI,R1	0
r3:	LODA,R2	v.rx1
	RETC,LT
	COMI,R2	63
	BCFR,GT	r4
	LODI,R2	63
r4:	LODZ	R2
	COMZ	R1
	RETC,LT
	COMI,R1	63
	RETC,GT
	LODA,R0	x8,R2
	STRA,R0	rc
	LODA,R0	x8,R1
	STRA,R0	ra
	LODA,R0	rc
	PPSL	C
	SUBA,R0	ra
	STRA,R0	rc		; bytes after the first one
	ANDI,R1	7
	LODA,R0	lm,R1
	STRA,R0	rl
	ANDI,R2	7
	LODA,R0	rm,R2
	STRA,R0	rr
	LODA,R1	rc
	BCFR,EQ	r5
	ANDA,R0	rl
	STRA,R0	rl
r5:	LODA,R3	ry
	COMI,R3	HIGH_-1
	RETC,GT
	LODA,R0	rowh,R3
	STRA,R0	ad
	LODA,R0	rowl,R3
	IORA,R0	ra
	STRA,R0	ad+1
	LODA,R0	v.rp
	ANDI,R0	3
	STRZ	R3
	LODA,R0	pc,R3
	STRA,R0	re		; for the even lines
	LODA,R0	v.rp
	RRR,R0
	RRR,R0
	ANDI,R0	3
	STRZ	R3
	LODA,R0	pc,R3
	STRA,R0	ro
r6:	LODA,R2	re
	LODA,R0	ry
	ANDI,R0	1
	BCTR,EQ	r7
	LODA,R2	ro
r7:	LODZ	R2		; old with c where the mask is set: ((old ^ c) & ~mask) ^ c
	EORA,R0	*ad
	STRZ	R1
	ANDA,R0	rl
	EORA,R0	*ad
	STRA,R0	*ad
	LODA,R3	rc
	BCTR,EQ	r9
	LODA,R0	*ad,R3
	EORZ	R2
	ANDA,R0	rr
	EORA,R0	*ad,R3
	STRA,R0	*ad,R3
	LODZ	R2
r8:	PPSL	C
	SUBI,R3	1
	BCTR,EQ	r9
	STRA,R0	*ad,R3
	BCTR,UN	r8
r9:	LODA,R0	ad+1
	CPSL	C
	ADDI,R0	8
	STRA,R0	ad+1
	LODA,R0	ad
	ADDI,R0	0
	STRA,R0	ad
	LODA,R1	ry
	CPSL	C
	ADDI,R1	1
	STRA,R1	ry
	LODA,R1	rn
	PPSL	C
	SUBI,R1	1
	STRA,R1	rn
	BCFA,EQ	r6
	RETC,UN
ry:	DS	1
rn:	DS	1
ra:	DS	1
rc:	DS	1
rl:	DS	1
rr:	DS	1
re:	DS	1
ro:	DS	1
; a picture of eight by eight made ps blocks large, its middle at rx0, its feet at ry0
f.draw_:	LODA,R3	v.ps
	STRA,R3	wn
	LODA,R0	dh,R3
	STRA,R0	wh
	LODA,R0	dl,R3
	STRA,R0	wl
	LODZ	R3
	CPSL	C
	RRR,R0
	STRA,R0	wx
	LODA,R0	v.rx0
	PPSL	C
	SUBA,R0	wx
	STRA,R0	wx
	LODA,R0	v.ry0
	PPSL	C
	SUBZ	R3
	STRA,R0	wy
	LODI,R0	0
	STRA,R0	wf
	STRA,R0	wf+1
d1:	LODA,R3	wf
	LODA,R0	*v.pp,R3
	STRZ	R2
	CPSL	C
	LODA,R0	wf+1
	ADDA,R0	wl
	STRA,R0	wf+1
	ADDA,R3	wh
	STRA,R3	wf
	LODA,R3	wy
	COMI,R3	HIGH_-1
	BCTA,GT	d9
	LODA,R1	wx
	LODI,R0	0
	STRA,R0	we
	LODA,R0	v.ps
	STRA,R0	wi
d2:	IORI,R2	0
	BCFA,LT	d5
	COMI,R1	63
	BCTR,GT	d5
	LODA,R0	rowh,R3
	STRA,R0	ad
	LODA,R0	rowl,R3
	STRA,R0	ad+1
	LODA,R0	x8,R1
	IORA,R0	ad+1
	STRA,R0	ad+1
	LODA,R0	bt,R1
	IORA,R0	*ad
	STRA,R0	*ad
d5:	BIRR,R1	d6
d6:	CPSL	C
	LODA,R0	we
	ADDA,R0	wl
	STRA,R0	we
	TPSL	C
	BCFR,EQ	d7
	CPSL	C
	RRL,R2
d7:	LODA,R0	wh
	BCTR,EQ	d8
d7a:	CPSL	C
	RRL,R2
	BDRR,R0	d7a
d8:	LODA,R0	wi
	PPSL	C
	SUBI,R0	1
	STRA,R0	wi
	BCFA,EQ	d2
d9:	LODA,R0	wy
	CPSL	C
	ADDI,R0	1
	STRA,R0	wy
	LODA,R0	wn
	PPSL	C
	SUBI,R0	1
	STRA,R0	wn
	BCFA,EQ	d1
	RETC,UN
wn:	DS	1
wh:	DS	1
wl:	DS	1
wx:	DS	1
wy:	DS	1
wf:	DS	2
we:	DS	1
wi:	DS	1
; a ray through the maze
f.march_:	LODI,R0	0
	STRA,R0	v.mn
	LODA,R1	v.mx
	LODA,R2	v.mx+1
g1:	CPSL	C
	ADDA,R2	v.ml+1
	ADDA,R1	v.ml
	CPSL	C
	LODA,R0	v.my+1
	ADDA,R0	v.mz+1
	STRA,R0	v.my+1
	LODA,R3	v.my
	ADDA,R3	v.mz
	STRA,R3	v.my
	ANDI,R3	7
	LODA,R0	v.MAZE,R3
	STRA,R0	mt
	LODZ	R1
	ANDI,R0	7
	STRZ	R3
	LODA,R0	rb,R3
	ANDA,R0	mt
	LODA,R3	v.mn
	CPSL	C
	ADDI,R3	1
	STRA,R3	v.mn
	IORI,R0	0
	BCFR,EQ	g2
	COMI,R3	60
	BCTA,LT	g1
g2:	STRA,R1	v.mx
	STRA,R2	v.mx+1
	RETC,UN
mt:	DS	1
; the letters that have changed. Every letter stands for three blocks on top of each other. The picture begins eight letters from the left, 16 places from one letter to the next on the right
f.cells:	LODI,R0	v.buf/256
	STRA,R0	b0
	STRA,R0	b1
	STRA,R0	b2
	LODI,R0	v.old_/256
	STRA,R0	o0
	STRA,R0	o1
	STRA,R0	o2
	LODI,R0	0
	STRA,R0	b0+1
	STRA,R0	cy
	LODI,R0	8
	STRA,R0	b1+1
	LODI,R0	16
	STRA,R0	b2+1
	LODI,R0	v.old_%256
	STRA,R0	o0+1
	LODI,R0	v.old_%256+8
	STRA,R0	o1+1
	LODI,R0	v.old_%256+16
	STRA,R0	o2+1
e1:	LODI,R3	0
e2:	LODA,R0	*b0,R3
	STRA,R0	c0
	EORA,R0	*o0,R3
	STRZ	R1
	LODA,R0	*b1,R3
	STRA,R0	c1.
	EORA,R0	*o1,R3
	IORZ	R1
	STRZ	R1
	LODA,R0	*b2,R3
	STRA,R0	c2.
	EORA,R0	*o2,R3
	IORZ	R1
	BCTA,EQ	e8
	STRA,R0	ce
	LODA,R0	c0
	STRA,R0	*o0,R3
	LODA,R0	c1.
	STRA,R0	*o1,R3
	LODA,R0	c2.
	STRA,R0	*o2,R3
	STRA,R3	cg.
	LODZ	R3		; place = SCREEN_ + (column + 1) * 128 + line
	CPSL	C
	ADDI,R0	1
	CPSL	C
	RRR,R0
	STRZ	R2
	LODI,R1	0
	RRR,R1
	CPSL	C
	ADDI,R2	SCREEN_/256
	STRA,R2	ad
	LODZ	R1
	IORA,R0	cy
	STRA,R0	ad+1
	LODA,R1	ce
e3:	LODI,R3	0
	LODA,R0	c0
	RRL,R0
	STRA,R0	c0
	RRL,R3
	LODA,R0	c1.
	RRL,R0
	STRA,R0	c1.
	RRL,R3
	LODA,R0	c2.
	RRL,R0
	STRA,R0	c2.
	RRL,R3
	IORI,R1	0
	BCFR,LT	e4
	ANDI,R3	7
	LODA,R0	shapes,R3
	STRA,R0	*ad
e4:	LODA,R0	ad+1
	CPSL	C
	ADDI,R0	16
	STRA,R0	ad+1
	LODA,R0	ad
	ADDI,R0	0
	STRA,R0	ad
	CPSL	C
	RRL,R1
	BCFA,EQ	e3
	LODA,R3	cg.
e8:	CPSL	C
	ADDI,R3	1
	COMI,R3	8
	BCTA,LT	e2
	LODI,R3	10		; the next line of letters: 24 on
e9:	LODA,R0	b0+1,R3
	CPSL	C
	ADDI,R0	24
	STRA,R0	b0+1,R3
	LODA,R0	b0,R3
	ADDI,R0	0
	STRA,R0	b0,R3
	PPSL	C
	SUBI,R3	2
	BCFR,LT	e9
	LODA,R0	cy
	CPSL	C
	ADDI,R0	1
	STRA,R0	cy
	COMI,R0	HIGH_/3
	BCTA,LT	e1
	RETC,UN
b0:	DS	2
b1:	DS	2
b2:	DS	2
o0:	DS	2
o1:	DS	2
o2:	DS	2
c0:	DS	1
c1.:	DS	1
c2.:	DS	1
ce:	DS	1
cy:	DS	1
cg.:	DS	1
shapes:	DB	0x20,0x1F,0x2D,0x3D,0x27,0x3A,0x22,0x23
