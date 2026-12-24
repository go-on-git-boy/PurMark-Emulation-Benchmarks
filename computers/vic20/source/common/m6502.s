; m6502.s : the quick parts for a picture with a bit for each point, lines one after the other, STRIDE bytes each, from _buf on
	.include "size.inc"
	.importzp sp
	.import popax, popa
	.import _spr_data, _spr_off, _spr_w, _spr_h
	.export _row, _span, _strip_, _line_, _spr, _clear_to, _pixels, _mulz, _mulsz, _scalez, _draw_init, _buf, _now, _rowl, _rowh
	.exportzp _ma, _mb, _mw, _gc, _gx0, _gx1, _gy, _gy1, _gstrip, _tick
	.zeropage
_gc:	.res 1
_ma:	.res 1
_mb:	.res 1
_mw:	.res 2
_gx0:	.res 1
_gx1:	.res 1
_gy:	.res 1
_gy1:	.res 1
_gstrip: .res 1
_tick:	.res 2
p:	.res 2
q:	.res 2
s:	.res 2
t:	.res 1
u:	.res 1
v:	.res 1
dx:	.res 1
dy:	.res 1
err:	.res 1
m:	.res 1
dir:	.res 1
dwn:	.res 1
wd:	.res 1
ht:	.res 1
col:	.res 1
cx:	.res 1
hi:	.res 2
lo:	.res 2
	.bss
_buf:	.res LINES*STRIDE
	.segment "SHIFTS" : absolute
	.align 256
	.ifdef HALF		; little memory: pictures only at even places, shifts by 2, 4 and 6
shifts:	.res 3*512
	.else
shifts:	.res 7*512
	.endif			; for shifts by 1 to 7: a byte moved to the right, and what falls out of it
	.segment "LOW" : absolute
	.align 256
sq_l:	.res 512
sq_h:	.res 512
_rowl:	.res LINES
_rowh:	.res LINES
	.ifndef HALF
even:	.res (PICT/2+1)*3	; one store after the other for a strip: the even lines, the odd ones
odd:	.res (PICT/2+1)*3
	.endif
	.segment "SMALL" : absolute
sel:	.res PICT/2+1
	.bss
	.ifdef HALF
even:	.res (PICT/2+1)*3	; one store after the other for a strip: the even lines, the odd ones
odd:	.res (PICT/2+1)*3
	.endif
seh:	.res PICT/2+1
sol:	.res PICT/2+1
soh:	.res PICT/2+1
	.rodata
pat0:	.byte 0,255,$88,$AA,$77,255,$F0,$80
pat1:	.byte 0,255,$22,$55,$DD,0,$0F,$08
bits:	.byte $80,$40,$20,$10,8,4,2,1
left:	.byte $ff,$7f,$3f,$1f,$0f,7,3,1
right:	.byte $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
	.code
_now:
@a:	lda _tick
	ldx _tick+1
	cpx _tick+1
	bne @a
	cmp _tick
	bne @a
	rts
; the pattern of gc for line gy, and p to its line
where:	ldy _gy
	lda _rowl,y
	sta p
	lda _rowh,y
	sta p+1
	ldx _gc
	tya
	lsr
	bcs @o
	lda pat0,x
	rts
@o:	lda pat1,x
	rts
_row:	jsr where
	ldy #STRIDE-1
@l:	sta (p),y
	dey
	bpl @l
	rts
_span:	jsr where
	sta v
	lda _gx1
	lsr
	lsr
	lsr
	sta t
	lda _gx0
	lsr
	lsr
	lsr
	tay
	lda _gx0
	and #7
	tax
	lda left,x
	sta m
	lda _gx1
	and #7
	tax
	lda right,x
	sta u
	cpy t
	bne @far
	and m
	sta u
	jmp @last
@far:	lda (p),y
	eor v
	and m
	eor (p),y
	sta (p),y
	lda v
	iny
	cpy t
	beq @last
@l:	sta (p),y
	iny
	cpy t
	bne @l
@last:	lda (p),y
	eor v
	and u
	eor (p),y
	sta (p),y
	rts
; lines gy to gy1 of a strip a byte wide
_strip_: lda _gy1
	cmp #255
	beq @r
	cmp _gy
	bcs :+
@r:	rts
:	ldx _gc
	lda pat0,x
	sta u
	lda pat1,x
	sta v
	lda _gy1		; even lines: from (gy+1)/2 to gy1/2
	lsr
	tay
	iny
	lda sel,y
	sta p
	lda seh,y
	sta p+1
	lda _gy
	clc
	adc #1
	ror
	tax
	lda sel,x
	sta @c+1
	lda seh,x
	sta @c+2
	ldy #0
	lda #$60
	sta (p),y
	ldx _gstrip
	lda u
@c:	jsr $ffff
	ldy #0
	lda #$9d
	sta (p),y
	lda _gy1		; odd lines: from gy/2 to (gy1-1)/2
	clc
	adc #1
	ror
	tay
	lda sol,y
	sta p
	lda soh,y
	sta p+1
	lda _gy
	lsr
	tax
	lda sol,x
	sta @d+1
	lda soh,x
	sta @d+2
	ldy #0
	lda #$60
	sta (p),y
	ldx _gstrip
	lda v
@d:	jsr $ffff
	ldy #0
	lda #$9d
	sta (p),y
	rts
; white points from gx0,gy to gx1,gy1
_line_:	lda _gx1
	cmp _gx0
	bcs :+
	ldx _gx0
	sta _gx0
	stx _gx1
	lda _gy
	ldx _gy1
	sta _gy1
	stx _gy
:	lda _gx1
	sec
	sbc _gx0
	sta dx
	ldx #0
	lda _gy1
	sec
	sbc _gy
	bcs :+
	eor #$ff
	adc #1
	dex
:	sta dy
	stx dir
	ldy _gy
	lda _rowl,y
	sta p
	lda _rowh,y
	sta p+1
	lda _gx0
	and #7
	tax
	lda bits,x
	sta m
	lda _gx0
	lsr
	lsr
	lsr
	tay
	lda dy
	cmp dx
	bcs steep
	ldx dx
	inx
	lda dx
	lsr
	sta err
	.ifdef ROOM
	jmp flat
	.else
@l:	lda m
	ora (p),y
	sta (p),y
	lsr m
	bcc :+
	ror m
	iny
:	lda err
	sec
	sbc dy
	bcs @n
	adc dx
	sta err
	bit dir
	bmi @up
	lda p
	clc
	adc #STRIDE
	sta p
	bcc @x
	inc p+1
	dex
	bne @l
	rts
@up:	lda p
	sec
	sbc #STRIDE
	sta p
	bcs @x
	dec p+1
	dex
	bne @l
	rts
@n:	sta err
@x:	dex
	bne @l
	rts
	.endif
steep:	ldx dy
	inx
	lda dy
	lsr
	sta err
@l:	lda m
	ora (p),y
	sta (p),y
	bit dir
	bmi @up
	lda p
	clc
	adc #STRIDE
	sta p
	bcc @x
	inc p+1
	bne @x
@up:	lda p
	sec
	sbc #STRIDE
	sta p
	bcs @x
	dec p+1
@x:	lda err
	sec
	sbc dx
	bcs @n
	adc dy
	sta err
	lsr m
	bcc @y
	ror m
	iny
@y:	dex
	bne @l
	rts
@n:	sta err
	dex
	bne @l
	rts
	.ifdef ROOM
; a line that is wider than high, with a piece of the program for each of the 8 points of a byte
flat:	stx cx			; how many points
	lda _gx0
	and #7
	tax
	lda at_l,x
	sta @go+1
	lda at_h,x
	sta @go+2
	lda #<STRIDE
	ldx #0
	bit dir
	bpl :+
	lda #<(-STRIDE)
	dex
:	sta m
	stx u
	ldx cx
	sec
@go:	jmp $ffff
	.repeat 8,I
	.ident(.sprintf("at%d",I)):
	.scope
	lda (p),y
	ora #$80 >> I
	sta (p),y
	lda err
	sbc dy
	bcs no
	adc dx
	sta err
	lda p
	clc
	adc m
	sta p
	lda p+1
	adc u
	sta p+1
	sec
	bcs nx
no:	sta err
nx:	dex
	bne :+
	rts
:	.if I=7
	iny
	jmp at0
	.endif
	.endscope
	.endrep
at_l:	.lobytes at0,at1,at2,at3,at4,at5,at6,at7
at_h:	.hibytes at0,at1,at2,at3,at4,at5,at6,at7
	.endif
	.ifdef MEN
; ---- void man_(void): figure gx0 (0 to 7) at byte gx1, moved by 2 * gstrip points, lines gy to gy + gy1 - 1; from _men on, 3 bytes a line: first all of what stays, then the picture
	.import _men
	.export _man_
_man_:	lda _gx0
	asl
	asl
	ora _gstrip
	tax
	lda mt_l,x
	ldy mt_h,x
	.repeat 3,I
	sta .ident(.sprintf("m%d",I))+1
	sty .ident(.sprintf("m%d",I))+2
	clc
	adc #MEN*3
	bcc :+
	iny
	clc
:	sta .ident(.sprintf("o%d",I))+1
	sty .ident(.sprintf("o%d",I))+2
	.if I<2
	sec			; back, and one on
	sbc #MEN*3-1
	bcs :+
	dey
:
	.endif
	.endrep
	ldy _gy
	lda _rowl,y
	clc
	adc _gx1
	sta p
	lda _rowh,y
	adc #0
	sta p+1
	ldx #0
man_l:	ldy #0
	lda (p),y
m0:	and $ffff,x
o0:	ora $ffff,x
	sta (p),y
	iny
	lda (p),y
m1:	and $ffff,x
o1:	ora $ffff,x
	sta (p),y
	iny
	lda (p),y
m2:	and $ffff,x
o2:	ora $ffff,x
	sta (p),y
	inx
	inx
	inx
	lda p
	clc
	adc #STRIDE
	sta p
	bcc :+
	inc p+1
:	dec _gy1
	bne man_l
	rts
mt_l:	.repeat 32,I
	.byte <(_men+I*MEN*6)
	.endrep
mt_h:	.repeat 32,I
	.byte >(_men+I*MEN*6)
	.endrep
	.endif
; ---- void spr(u8 id,s16 x,s16 y): bytes of mask (set: stays) and picture in turn
_spr:	sta q			; y
	stx q+1
	jsr popax
	sta s
	stx s+1
	jsr popa
	tay
	lda _spr_w,y
	clc
	adc #7
	lsr
	lsr
	lsr
	sta wd
	lda _spr_h,y
	sta ht
	tya
	asl
	tay
	lda _spr_off,y
	clc
	adc #<_spr_data
	sta hi			; for now: where the picture is
	lda _spr_off+1,y
	adc #>_spr_data
	sta hi+1
	lda s			; which byte
	.ifdef HALF
	and #6
	.else
	and #7
	.endif
	sta cx
	lda s+1
	cmp #$80
	ror s+1
	ror s
	cmp #$80
	lda s+1
	cmp #$80
	ror s+1
	ror s
	lda s+1
	cmp #$80
	ror s+1
	ror s
	lda s+1
	beq :+
	cmp #$ff
	bne @no
	lda s
	bpl @no
	bmi @xok
:	lda s
	cmp #STRIDE
	bcs @no
@xok:	lda s
	sta col
	lda q+1
	beq @down
	cmp #$ff
	bne @no
	lda ht			; begins above the picture
	clc
	adc q
	bcc @no
	beq @no
	sta ht
@skip:	lda hi
	clc
	adc wd
	bcc :+
	inc hi+1
	clc
:	adc wd
	sta hi
	bcc :+
	inc hi+1
:	inc q
	bne @skip
	beq @on
@no:	rts
@down:	lda q
	cmp #PICT
	bcs @no
	lda #PICT
	sec
	sbc q
	cmp ht
	bcs @on
	sta ht
@on:	lda hi
	sta s
	lda hi+1
	sta s+1
	ldx cx			; the tables for this shift
	beq @tz
	dex
	.ifdef HALF
	dex
	txa
	.else
	txa
	asl
	.endif
	clc
	adc #>shifts
	sta @h1+2
	sta @h2+2
	adc #1
	sta @l1+2
	sta @l2+2
@tz:	ldy q
	lda _rowl,y
	sta p
	lda _rowh,y
	sta p+1
	lda cx
	bne @lines
	jmp flush
@lines:	ldy #0
	lda col
	sta v
	lda wd
	sta u
@b:	lda (s),y
	eor #$ff
	beq @none
	sta m
	iny
	lda (s),y
	sta err
	sty t
	ldy v
	bmi @r
	cpy #STRIDE
	bcs @r
	ldx m
@h1:	lda shifts,x
	eor #$ff
	and (p),y
	ldx err
@h2:	ora shifts,x
	sta (p),y
@r:	iny
	cpy #STRIDE
	bcs @r2
	ldx m
@l1:	lda shifts+256,x
	beq @r2
	eor #$ff
	and (p),y
	ldx err
@l2:	ora shifts+256,x
	sta (p),y
@r2:	inc v
	ldy t
	iny
	dec u
	bne @b
	beq @nl
@none:	iny
	iny
	inc v
	dec u
	bne @b
@nl:	tya
	clc
	adc s
	sta s
	bcc :+
	inc s+1
	clc
:	lda p
	adc #STRIDE
	sta p
	bcc :+
	inc p+1
:	dec ht
	bne @lines
	rts
flush:	ldy #0
	lda col
	sta v
	lda wd
	sta u
@b:	lda (s),y
	sta m
	iny
	lda (s),y
	sta err
	iny
	sty t
	ldy v
	bmi @r
	cpy #STRIDE
	bcs @r
	lda (p),y
	and m
	ora err
	sta (p),y
@r:	inc v
	ldy t
	dec u
	bne @b
	tya
	clc
	adc s
	sta s
	bcc :+
	inc s+1
	clc
:	lda p
	adc #STRIDE
	sta p
	bcc :+
	inc p+1
:	dec ht
	bne flush
	rts
; ---- void clear_to(u8 lines)
_clear_to: cmp #0
	beq @r
	sta cx
	lda #STRIDE
	jsr mul
	sta t
	stx u
	lda #<_buf
	sta p
	lda #>_buf
	sta p+1
	ldy #0
	tya
	ldx u
	beq @e
@l:	.repeat 8
	sta (p),y
	iny
	.endrep
	bne @l
	inc p+1
	dex
	bne @l
@e:	ldy t
	beq @r
@k:	dey
	sta (p),y
	bne @k
@r:	rts
; u16 pixels(void): h = (h turned to the left) + byte
_pixels: lda #<_buf
	sta p
	lda #>_buf
	sta p+1
	lda #0
	sta q
	sta q+1
	ldx #PICT
@y:	ldy #0
@x:	lda q+1
	asl
	rol q
	rol q+1
	lda (p),y
	clc
	adc q
	sta q
	bcc :+
	inc q+1
:	iny
	cpy #STRIDE
	bne @x
	tya
	clc
	adc p
	sta p
	bcc :+
	inc p+1
:	dex
	bne @y
	lda q
	ldx q+1
	rts
; ---- a * b = sq(a + b) - sq(a - b)
_mulz:	lda _ma
	ldx _mb
	stx cx
; x:a = a * cx
mul:	sta u
	sec
	sbc cx
	bcs :+
	eor #$ff
	adc #1
:	tay
	lda u
	clc
	adc cx
	tax
	bcs @h
	lda sq_l,x
	sec
	sbc sq_l,y
	pha
	lda sq_h,x
	sbc sq_h,y
	tax
	pla
	rts
@h:	lda sq_l+256,x
	sbc sq_l,y
	pha
	lda sq_h+256,x
	sbc sq_h,y
	tax
	pla
	rts
; s16 mulsz(void): ma * mb with signs
_mulsz:	lda _ma
	eor _mb
	sta v
	lda _mb
	bpl :+
	eor #$ff
	clc
	adc #1
:	sta cx
	lda _ma
	bpl :+
	eor #$ff
	clc
	adc #1
:	jsr mul
	bit v
	bpl :+
	tay
	txa
	eor #$ff
	tax
	tya
	eor #$ff
	clc
	adc #1
	bcc :+
	inx
:	rts
; u16 scalez(void): mw * mb / 256
_scalez: lda _mb
	sta cx
	lda _mw
	jsr mul
	stx m
	lda _mw+1
	jsr mul
	clc
	adc m
	bcc :+
	inx
:	rts
; ---- void draw_init(void): the tables
_draw_init:
	lda #0			; squares / 4: from x to x + 1 it is (x + 1) / 2 more
	sta p
	sta p+1
	tax
@q1:	lda p
	sta sq_l,x
	lda p+1
	sta sq_h,x
	txa
	clc
	adc #1
	ror
	jsr more
	bne @q1
@q2:	lda p
	sta sq_l+256,x
	lda p+1
	sta sq_h+256,x
	txa
	clc
	adc #1
	ror
	ora #$80
	jsr more
	bne @q2
	lda #<_buf		; lines
	ldy #>_buf
@w:	sta _rowl,x
	pha
	tya
	sta _rowh,x
	pla
	clc
	adc #STRIDE
	bcc :+
	iny
:	inx
	cpx #LINES
	bne @w
	lda #<shifts		; shifts
	sta p
	sta q
	lda #>shifts
	sta p+1
	sta q+1
	inc q+1
	.ifdef HALF
	lda #2
	.else
	lda #1
	.endif
	sta cx
@s:	ldy #0
@sb:	tya
	sta t
	lda #0
	sta u
	ldx cx
:	lsr t
	ror u
	dex
	bne :-
	lda t
	sta (p),y
	lda u
	sta (q),y
	iny
	bne @sb
	inc p+1
	inc p+1
	inc q+1
	inc q+1
	inc cx
	.ifdef HALF
	inc cx
	.endif
	lda cx
	cmp #8
	bne @s
	lda #<even		; the stores
	sta p
	lda #>even
	sta p+1
	lda #<odd
	sta q
	lda #>odd
	sta q+1
	ldx #0
@t:	lda p
	sta sel,x
	lda p+1
	sta seh,x
	lda q
	sta sol,x
	lda q+1
	sta soh,x
	stx t
	txa
	asl
	tax
	ldy #0
	lda #$9d
	sta (p),y
	sta (q),y
	iny
	lda _rowl,x
	sta (p),y
	lda _rowl+1,x
	sta (q),y
	iny
	lda _rowh,x
	sta (p),y
	lda _rowh+1,x
	sta (q),y
	lda p
	clc
	adc #3
	sta p
	bcc :+
	inc p+1
	clc
:	lda q
	adc #3
	sta q
	bcc :+
	inc q+1
:	ldx t
	inx
	cpx #PICT/2+1
	bne @t
	rts
more:	clc
	adc p
	sta p
	bcc :+
	inc p+1
:	inx
	rts
