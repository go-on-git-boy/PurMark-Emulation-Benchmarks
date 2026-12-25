; draw68.s : drawing for small.c on the 6800 and its relatives. 64 blocks wide, HIGH_ blocks high, 8 bytes a line
; tables begin the program, at a page
	.setcpu 6800
	.export _put_
	.export _rect_
	.export _line_
	.export _draw_
	.export _march_
	.export _clear_
	.export _rx0
	.export _rx1
	.export _ry0
	.export _ry1
	.export _rp
	.export _ps
	.export _pp
	.export _mx
	.export _my
	.export _ml
	.export _mz
	.export _mn
	.export tptr
	.export ptr
	.zp
_rx0:	.byte 0
_rx1:	.byte 0
_ry0:	.byte 0
_ry1:	.byte 0
_rp:	.byte 0
_ps:	.byte 0
_pp:	.word 0
_mx:	.word 0
_my:	.word 0
_ml:	.word 0
_mz:	.word 0
_mn:	.byte 0
tptr:	.word 0		; its first byte always is the page of the tables
ptr:	.word 0
rows:	.byte 0
cnt:	.byte 0
p0:	.byte 0
p1:	.byte 0
lm:	.byte 0
rm:	.byte 0
nl:	.byte 0
nr:	.byte 0
l0:	.byte 0
l1:	.byte 0
r0:	.byte 0
r1:	.byte 0
bit:	.byte 0
dx:	.word 0
dy:	.word 0
e:	.word 0
f:	.word 0
ex:	.byte 0
ey:	.byte 0
sx:	.byte 0
sy:	.byte 0
step:	.word 0
rowbits: .byte 0
last:	.byte 0
xx0:	.byte 0
LINE:	.word 0
	.word 0
	.word 0
	.word 0
	.code
; ptr = place of line A (0 to 63)
place:	clrb
	lsra
	rorb
	lsra
	rorb
	lsra
	rorb
	lsra
	rorb
	lsra
	rorb
	addb #<_buf
	adca #>_buf
	stab @ptr+1
	staa @ptr
	rts
_put_:	ldaa @_rx0
	cmpa #64
	bcc putr
	ldaa @_ry0
	cmpa #HIGH_
	bcc putr
	bsr place
	ldab @_rx0
	tba
	anda #7
	adda #<BITS
	staa @tptr+1
	lsrb
	lsrb
	lsrb
	addb @ptr+1
	stab @ptr+1
	bcc put1
	inc ptr
put1:	ldx @tptr
	ldaa 0,x
	ldx @ptr
	oraa 0,x
	staa 0,x
putr:	rts
; a square from rx0,ry0 to rx1,ry1 with the pattern rp: bits 0, 1 = right, left point of the even lines, 2, 3 = of the odd lines
_rect_:	jsr _poll
	ldaa @_ry0
	bpl re1
	clra
	staa @_ry0
re1:	ldab @_ry1
	bmi putr
	cmpb #HIGH_
	bcs re2
	ldab #HIGH_-1
re2:	sba
	bgt putr
	nega
	inca
	staa @rows
	ldaa @_rx0
	bpl re3
	clra
	staa @_rx0
re3:	ldab @_rx1
	bmi putr
	cmpb #64
	bcs re4
	ldab #63
	stab @_rx1
re4:	cba
	bgt putr
	ldaa @_rp		; the two bytes of the pattern
	tab
	anda #3
	adda #<PATS
	staa @tptr+1
	ldx @tptr
	ldaa 0,x
	lsrb
	lsrb
	addb #<PATS
	stab @tptr+1
	ldx @tptr
	ldab 0,x
	ror _ry0
	bcc re5
	psha
	tba
	pulb
re5:	rol _ry0
	staa @p0
	stab @p1
	ldab @_rx0		; the masks
	andb #7
	addb #<LEFTS
	stab @tptr+1
	ldx @tptr
	ldab 0,x
	stab @lm
	ldab @_rx1
	andb #7
	addb #<RIGHTS
	stab @tptr+1
	ldx @tptr
	ldab 0,x
	stab @rm
	ldaa @_ry0
	jsr place
	ldab @_rx0
	lsrb
	lsrb
	lsrb
	ldaa @_rx1
	lsra
	lsra
	lsra
	sba
	staa @cnt
	addb @ptr+1
	stab @ptr+1
	bcc re6
	inc ptr
re6:	tsta
	jeq one
	bsr parts
	ldab @rm
	ldaa @p0
	anda @rm
	staa @r0
	ldaa @p1
	anda @rm
	staa @r1
	comb
	stab @nr
; several bytes: a line of p0, then one of p1
many:	ldx @ptr
	ldaa 0,x
	anda @nl
	oraa @l0
	staa 0,x
	ldaa @p0
	ldab @cnt
	bra mn2
mn1:	staa 0,x
mn2:	inx
	decb
	bne mn1
	ldaa 0,x
	anda @nr
	oraa @r0
	staa 0,x
	dec rows
	beq rer
	ldaa @ptr+1
	adda #8
	staa @ptr+1
	bcc mn3
	inc ptr
mn3:	ldx @ptr
	ldaa 0,x
	anda @nl
	oraa @l1
	staa 0,x
	ldaa @p1
	ldab @cnt
	bra mn5
mn4:	staa 0,x
mn5:	inx
	decb
	bne mn4
	ldaa 0,x
	anda @nr
	oraa @r1
	staa 0,x
	dec rows
	beq rer
	ldaa @ptr+1
	adda #8
	staa @ptr+1
	bcc many
	inc ptr
	bra many
; l0, l1, nl from the mask lm
parts:	ldab @lm
	ldaa @p0
	anda @lm
	staa @l0
	ldaa @p1
	anda @lm
	staa @l1
	comb
	stab @nl
rer:	rts
one:	ldaa @lm
	anda @rm
	staa @lm
	bsr parts
	ldab @rows
on1:	ldx @ptr
on2:	ldaa 0,x
	anda @nl
	oraa @l0
	staa 0,x
	decb
	beq rer
	ldaa 8,x
	anda @nl
	oraa @l1
	staa 8,x
	decb
	beq rer
	ldaa @ptr+1
	adda #16
	staa @ptr+1
	bcc on1
	inc ptr
	bra on1
; a line from rx0,ry0 to rx1,ry1; points outside are left out
_line_:	jsr _poll
	ldaa @_rx1
	staa @ex
	ldab @_rx0
	bsr dist
	staa @dx+1
	stab @dx
	ldaa @sx
	staa @sy		; keep the direction of x for a moment
	ldaa @_ry1
	staa @ey
	ldab @_ry0
	bsr dist
	staa @dy+1
	stab @dy
	ldaa @sx
	ldab @sy
	staa @sy
	stab @sx
	ldab @dx+1		; e = dx - dy
	ldaa @dx
	subb @dy+1
	sbca @dy
	stab @e+1
	staa @e
	ldaa @_ry0		; the place of the first point, also outside
	clrb
	asra
	rorb
	asra
	rorb
	asra
	rorb
	asra
	rorb
	asra
	rorb
	addb #<_buf
	adca #>_buf
	stab @ptr+1
	staa @ptr
	clra
	ldab @_rx0
	bpl li1
	coma
li1:	asrb
	asrb
	asrb
	addb @ptr+1
	adca @ptr
	stab @ptr+1
	staa @ptr
	ldaa @_rx0
	anda #7
	adda #<BITS
	staa @tptr+1
	ldx @tptr
	ldaa 0,x
	staa @bit
	jmp point
; distance from B to A without sign: B, A; sx = 0 up, 1 down
dist:	clr sx
	stab @f
	clrb
	suba @f			; signed bytes: the difference has nine bits
	bvc di1
	bmi di2			; too far to the right: A is right as it is, 128 to 255
	bra di3
di1:	bpl di2
di3:	inc sx
	nega
di2:	rts
point:	ldaa @_rx0
	cmpa #64
	bcc li5
	ldaa @_ry0
	cmpa #HIGH_
	bcc li5
	ldx @ptr
	ldaa @bit
	oraa 0,x
	staa 0,x
li5:	ldaa @_rx0
	cmpa @ex
	bne li6
	ldaa @_ry0
	cmpa @ey
	bne li6
	rts
li6:	ldab @e+1
	ldaa @e
	aslb
	rola
	stab @f+1
	staa @f
	addb @dy+1		; 2 e + dy > 0
	adca @dy
	bmi li7
	bne li8
	tstb
	beq li7
li8:	ldab @e+1
	ldaa @e
	subb @dy+1
	sbca @dy
	stab @e+1
	staa @e
	ldaa @sx
	bne left
	inc _rx0
	lsr bit
	bcc li7
	ror bit
	ldx @ptr
	inx
	stx @ptr
	bra li7
left:	dec _rx0
	asl bit
	bcc li7
	rol bit
	ldx @ptr
	dex
	stx @ptr
li7:	ldab @f+1
	ldaa @f
	subb @dx+1		; 2 e - dx < 0
	sbca @dx
	jpl point
	ldab @e+1
	ldaa @e
	addb @dx+1
	adca @dx
	stab @e+1
	staa @e
	ldaa @sy
	bne up
	inc _ry0
	ldaa @ptr+1
	adda #8
	staa @ptr+1
	jcc point
	inc ptr
	jmp point
up:	dec _ry0
	ldaa @ptr+1
	suba #8
	staa @ptr+1
	jcc point
	dec ptr
	jmp point
; the picture pp of 8 by 8 points as large as ps blocks, middle at rx0, feet at ry0
_draw_:	jsr _poll
	ldaa @_ps
	staa @rows
	tab
	lsrb
	ldaa @_rx0
	sba
	staa @xx0
	ldaa @_ry0
	suba @_ps
	staa @_ry0
	clra			; how far one block goes in the picture, 256 = one point: 2048 / size, 12 bits, the remainder in A
	staa @step
	staa @step+1
	ldab #0x80
	stab @f
	staa @f+1
	ldab #12
	stab @cnt
	clrb
dr1:	asl step+1
	rol step
	asl f+1
	rol f
	rolb
	subb @_ps
	bcc dr2
	addb @_ps
	bra dr3
dr2:	inc step+1
dr3:	dec cnt
	bne dr1
	ldaa #255
	staa @last
	clra
	staa @e
	staa @e+1
drow:	ldaa @e
	cmpa @last
	beq same
	staa @last		; a new line of the picture: as points in the 8 bytes LINE
	adda @_pp+1
	staa @f+1
	ldaa @_pp
	adca #0
	staa @f
	ldx @f
	ldaa 0,x
	staa @rowbits
	ldx #0
	stx @LINE
	stx @LINE+2
	stx @LINE+4
	stx @LINE+6
	stx @f			; f = how far in the line
	ldaa @xx0
	staa @_rx0
	ldaa @_ps
	staa @cnt
dr4:	ldaa @rowbits
	beq same		; no more points to the right
	bpl dr5
	ldab @_rx0
	cmpb #64
	bcc dr5
	tba
	anda #7
	adda #<BITS
	staa @tptr+1
	ldx @tptr
	ldaa 0,x
	lsrb
	lsrb
	lsrb
	addb #<LINE
	stab @dy+1
	clr dy
	ldx @dy
	oraa 0,x
	staa 0,x
dr5:	inc _rx0
	ldab @f+1
	addb @step+1
	stab @f+1
	ldaa #0
	adca @step
	beq dr7
dr6:	asl rowbits
	deca
	bne dr6
dr7:	dec cnt
	bne dr4
same:	ldaa @_ry0
	cmpa #HIGH_
	bcc dr9
	jsr place
	ldx @ptr
	ldaa @LINE
	beq a1
	oraa 0,x
	staa 0,x
a1:	ldaa @LINE+1
	beq a2
	oraa 1,x
	staa 1,x
a2:	ldaa @LINE+2
	beq a3
	oraa 2,x
	staa 2,x
a3:	ldaa @LINE+3
	beq a4
	oraa 3,x
	staa 3,x
a4:	ldaa @LINE+4
	beq a5
	oraa 4,x
	staa 4,x
a5:	ldaa @LINE+5
	beq a6
	oraa 5,x
	staa 5,x
a6:	ldaa @LINE+6
	beq a7
	oraa 6,x
	staa 6,x
a7:	ldaa @LINE+7
	beq dr9
	oraa 7,x
	staa 7,x
dr9:	ldab @e+1
	ldaa @e
	addb @step+1
	adca @step
	stab @e+1
	staa @e
	inc _ry0
	dec rows
	beq drr
	jmp drow
drr:	rts
; from mx,my in steps of ml,mz to a wall, 60 steps at most
_march_: jsr _poll
	clr _mn
m1:	ldab @_mx+1
	ldaa @_mx
	addb @_ml+1
	adca @_ml
	stab @_mx+1
	staa @_mx
	anda #7
	staa @f
	ldab @_my+1
	ldaa @_my
	addb @_mz+1
	adca @_mz
	stab @_my+1
	staa @_my
	anda #7
	asla
	asla
	asla
	adda @f
	adda #<CELLS
	staa @tptr+1
	inc _mn
	ldaa @_mn
	cmpa #60
	beq m2
	ldx @tptr
	ldaa 0,x
	beq m1
m2:	rts
_clear_: jsr _poll
	ldx #_buf
	ldab #HIGH_
cl1:	clr 0,x
	clr 1,x
	clr 2,x
	clr 3,x
	clr 4,x
	clr 5,x
	clr 6,x
	clr 7,x
	inx
	inx
	inx
	inx
	inx
	inx
	inx
	inx
	decb
	bne cl1
	rts
