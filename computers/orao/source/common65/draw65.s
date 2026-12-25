; draw65.s : drawing for small.c on the 6502. 64 blocks wide, HIGH_ blocks high, 8 bytes a line. buf begins at a page
	.export _put_,_rect_,_line_,_draw_,_march_,_clear_
	.exportzp _rx0,_rx1,_ry0,_ry1,_rp,_ps,_pp,_mx,_my,_ml,_mz,_mn,ptr
	.import _buf,_poll
	.zeropage
_rx0:	.res 1
_rx1:	.res 1
_ry0:	.res 1
_ry1:	.res 1
_rp:	.res 1
_ps:	.res 1
_pp:	.res 2
_mx:	.res 2
_my:	.res 2
_ml:	.res 2
_mz:	.res 2
_mn:	.res 1
ptr:	.res 2
rows:	.res 1
cnt:	.res 1
p0:	.res 1
p1:	.res 1
lm:	.res 1
rm:	.res 1
b0:	.res 1
b1:	.res 1
bit_:	.res 1
dx_:	.res 2
dy_:	.res 2
e:	.res 2
tmp2f:	.res 2
endx:	.res 1
endy:	.res 1
dirx:	.res 1
diry:	.res 1
step:	.res 2
rowbits: .res 1
last:	.res 1
xx0:	.res 1
LINE:	.res 8
	.rodata
BITS:	.byte 128,64,32,16,8,4,2,1
LEFTS:	.byte 255,127,63,31,15,7,3,1
RIGHTS:	.byte 128,192,224,240,248,252,254,255
PATS:	.byte 0,$aa,$55,255
CELLS:	.byte 1,0,0,0,1,0,0,0
	.byte 0,0,0,0,0,0,1,0
	.byte 0,0,1,0,0,0,0,0
	.byte 1,0,0,0,1,1,0,0
	.byte 0,0,0,0,0,0,0,0
	.byte 0,1,1,0,0,0,1,0
	.byte 0,0,0,0,1,0,0,0
	.byte 0,1,0,0,0,0,0,0
	.code
; ptr = place of line A (0 to 63)
place:	tax
	asl
	asl
	asl
	sta ptr
	txa
	lsr
	lsr
	lsr
	lsr
	lsr
	clc
	adc #>_buf
	sta ptr+1
	rts
_put_:	lda _rx0
	cmp #64
	bcs putr
	lda _ry0
	cmp #HIGH_
	bcs putr
	jsr place
	lda _rx0
	and #7
	tax
	lda _rx0
	lsr
	lsr
	lsr
	tay
	lda BITS,x
	ora (ptr),y
	sta (ptr),y
putr:	rts
; a square from rx0,ry0 to rx1,ry1 with the pattern rp: bits 0, 1 = right, left point of the even lines, 2, 3 = of the odd lines
_rect_:	jsr _poll
	lda _ry0
	bpl @1
	lda #0
	sta _ry0
@1:	lda _ry1
	bmi putr
	cmp #HIGH_
	bcc @2
	lda #HIGH_-1
@2:	sec
	sbc _ry0
	bcc putr
	sta rows
	inc rows
	lda _rx0
	bpl @3
	lda #0
	sta _rx0
@3:	lda _rx1
	bmi putr
	cmp #64
	bcc @4
	lda #63
	sta _rx1
@4:	cmp _rx0
	bcc putr
	and #7
	tax
	lda RIGHTS,x
	sta rm
	lda _rx0
	and #7
	tax
	lda LEFTS,x
	sta lm
	lda _rp			; the two bytes of the pattern
	and #3
	tax
	lda PATS,x
	sta p0
	lda _rp
	lsr
	lsr
	and #3
	tax
	lda PATS,x
	sta p1
	lda _ry0
	lsr
	bcc @5
	ldx p0
	lda p1
	sta p0
	stx p1
@5:	lda _rx0
	lsr
	lsr
	lsr
	sta b0
	lda _rx1
	lsr
	lsr
	lsr
	sta b1
	lda _ry0
	jsr place
	ldy b0
	cpy b1
	beq one
many:	ldy b0
	lda (ptr),y
	eor p0
	and lm
	eor (ptr),y
	sta (ptr),y
	lda p0
	iny
	cpy b1
	beq @2
@1:	sta (ptr),y
	iny
	cpy b1
	bne @1
@2:	eor (ptr),y
	and rm
	eor (ptr),y
	sta (ptr),y
	dec rows
	beq rer
	jsr down
	jmp many
down:	ldx p0
	lda p1
	sta p0
	stx p1
	lda ptr
	clc
	adc #8
	sta ptr
	bcc rer
	inc ptr+1
rer:	rts
one:	lda lm
	and rm
	sta lm
@1:	lda (ptr),y
	eor p0
	and lm
	eor (ptr),y
	sta (ptr),y
	dec rows
	beq rer
	jsr down
	jmp @1
; distance from X to A (signed) without its sign to A, the direction to Y: 0 up, 1 down
dist:	stx tmp2f
	ldy #0
	sec
	sbc tmp2f
	bvc @1
	bmi @3			; too far to the right: A is right as it is, 128 to 255
	bpl @2
@1:	bpl @3
@2:	iny
	eor #255
	clc
	adc #1
@3:	rts
; a line from rx0,ry0 to rx1,ry1; points outside are left out
_line_:	jsr _poll
	lda #0
	sta dx_+1
	sta dy_+1
	lda _rx1
	sta endx
	ldx _rx0
	jsr dist
	sta dx_
	sty dirx
	lda _ry1
	sta endy
	ldx _ry0
	jsr dist
	sta dy_
	sty diry
	lda dx_			; e = dx - dy
	sec
	sbc dy_
	sta e
	lda #0
	sbc #0
	sta e+1
	lda _ry0		; the place of the first point, also outside: 8 y + x / 8 with signs
	asl
	asl
	asl
	sta ptr
	lda _ry0
	lsr
	lsr
	lsr
	lsr
	lsr
	ldx _ry0
	bpl @1
	ora #$F8
@1:	clc
	adc #>_buf
	sta ptr+1
	lda _rx0
	lsr
	lsr
	lsr
	ldy #0
	ldx _rx0
	bpl @2
	ora #$E0
	dey
@2:	clc
	adc ptr
	sta ptr
	tya
	adc ptr+1
	sta ptr+1
	lda _rx0
	and #7
	tax
	lda BITS,x
	sta bit_
point:	lda _rx0
	cmp #64
	bcs @1
	lda _ry0
	cmp #HIGH_
	bcs @1
	ldy #0
	lda (ptr),y
	ora bit_
	sta (ptr),y
@1:	lda _rx0
	cmp endx
	bne @2
	lda _ry0
	cmp endy
	bne @2
	rts
@2:	lda e			; tmp2f = 2 e
	asl
	sta tmp2f
	lda e+1
	rol
	sta tmp2f+1
	lda tmp2f			; tmp2f + dy > 0
	clc
	adc dy_
	tax
	lda tmp2f+1
	adc dy_+1
	bmi @5
	bne @3
	cpx #0
	beq @5
@3:	lda e
	sec
	sbc dy_
	sta e
	bcs @4
	dec e+1
@4:	lda dirx
	bne @left
	inc _rx0
	lsr bit_
	bcc @5
	ror bit_
	inc ptr
	bne @5
	inc ptr+1
	bne @5
@left:	dec _rx0
	asl bit_
	bcc @5
	rol bit_
	lda ptr
	bne @6
	dec ptr+1
@6:	dec ptr
@5:	lda tmp2f			; tmp2f - dx < 0
	sec
	sbc dx_
	lda tmp2f+1
	sbc dx_+1
	bpl point
	lda e
	clc
	adc dx_
	sta e
	bcc @7
	inc e+1
@7:	lda diry
	bne @up
	inc _ry0
	lda ptr
	clc
	adc #8
	sta ptr
	bcc @8
	inc ptr+1
@8:	jmp point
@up:	dec _ry0
	lda ptr
	sec
	sbc #8
	sta ptr
	bcs @8
	dec ptr+1
	jmp point
; the picture pp of 8 by 8 points as large as ps blocks, middle at rx0, feet at ry0
_draw_:	jsr _poll
	lda _ps
	sta rows
	lsr
	sta tmp2f
	lda _rx0
	sec
	sbc tmp2f
	sta xx0
	lda _ry0
	sec
	sbc _ps
	sta _ry0
	lda #0			; how far one block goes in the picture, 256 = one point: 2048 / size, 12 bits, the remainder in A
	sta step
	sta step+1
	sta tmp2f
	lda #$80
	sta tmp2f+1
	ldx #12
	lda #0
@1:	asl step
	rol step+1
	asl tmp2f
	rol tmp2f+1
	rol
	cmp _ps
	bcc @2
	sbc _ps
	inc step
@2:	dex
	bne @1
	lda #255
	sta last
	lda #0
	sta e
	sta e+1
drow:	lda e+1
	cmp last
	beq same
	sta last		; a new line of the picture: as points in the 8 bytes LINE
	tay
	lda (_pp),y
	sta rowbits
	lda #0
	ldx #7
@1:	sta LINE,x
	dex
	bpl @1
	sta tmp2f			; how far in the line
	lda xx0
	sta _rx0
	lda _ps
	sta cnt
@2:	lda rowbits
	beq same		; no more points to the right
	bpl @3
	lda _rx0
	cmp #64
	bcs @3
	and #7
	tax
	lda _rx0
	lsr
	lsr
	lsr
	tay
	lda BITS,x
	ora LINE,y
	sta LINE,y
@3:	inc _rx0
	lda tmp2f
	clc
	adc step
	sta tmp2f
	lda #0
	adc step+1
	beq @5
	tax
@4:	asl rowbits
	dex
	bne @4
@5:	dec cnt
	bne @2
same:	lda _ry0
	cmp #HIGH_
	bcs @9
	jsr place
	ldy #7
@6:	lda LINE,y
	beq @7
	ora (ptr),y
	sta (ptr),y
@7:	dey
	bpl @6
@9:	lda e
	clc
	adc step
	sta e
	lda e+1
	adc step+1
	sta e+1
	inc _ry0
	dec rows
	beq drend
	jmp drow
drend:
	rts
; from mx,my in steps of ml,mz to a wall, 60 steps at most
_march_: jsr _poll
	ldy #0
@1:	lda _mx
	clc
	adc _ml
	sta _mx
	lda _mx+1
	adc _ml+1
	sta _mx+1
	and #7
	sta tmp2f
	lda _my
	clc
	adc _mz
	sta _my
	lda _my+1
	adc _mz+1
	sta _my+1
	and #7
	asl
	asl
	asl
	ora tmp2f
	tax
	iny
	cpy #60
	beq @2
	lda CELLS,x
	beq @1
@2:	sty _mn
	rts
_clear_: jsr _poll
	lda #0
	tax
@1:	sta _buf,x
	inx
	bne @1
	ldx #<(HIGH_*8-256)
@2:	dex
	sta _buf+256,x
	bne @2
	rts
