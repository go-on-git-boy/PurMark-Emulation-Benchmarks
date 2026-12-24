; fast.s : start of the program, interrupts, and the parts that have to be quick
	.setcpu "65C02"
	.importzp sp
	.import _main, __BSS_RUN__, __BSS_SIZE__, __ASSET_LOAD__, _sinq, _ray_lo, _ray_hi, _fish, _maze
	.export __STARTUP__ : absolute = 1
	.exportzp _tick, _sx, _sy, _sa, _sf, _sz, _vc, _vs, _cx, _cy, _base, _yaw, _lines
	.export _store, _fetch, _unpack, _ground, _spr, _spr_go, _spr_end, _squares, _rays, _smul, _walls_in, _clear, _now
	.export _l_x, _l_h, _l_v, _depth, _hgt, _st_lo, _st_hi
AL=$9F20
AM=$9F21
AH=$9F22
D0=$9F23
D1=$9F24
CTRL=$9F25
	.zeropage
_tick:	.res 2
line:	.res 1
_lines:	.res 1
_sx:	.res 2
_sy:	.res 2
_sa:	.res 2
_sf:	.res 1
_sz:	.res 1
_vc:	.res 1			; cosine and sine of the view, -127 to 127
_vs:	.res 1
_cx:	.res 2			; place of the viewer, 8.8
_cy:	.res 2
_base:	.res 2			; where to draw, video address / 256 and its highest bit
_yaw:	.res 2
p:	.res 2
q:	.res 2
r:	.res 2
t:	.res 2
a0:	.res 2
b0:	.res 2
a1:	.res 2
b1:	.res 2
mc:	.res 2
ms:	.res 2
cnt:	.res 1
dl:	.res 1
dm:	.res 1
dh:	.res 1
gc:	.res 8
col:	.res 1
ang:	.res 1
quad:	.res 1
si:	.res 1
co:	.res 1
ex:	.res 2
ey:	.res 2
wx:	.res 2
wy:	.res 2
gx:	.res 1
gy:	.res 1
way:	.res 2
tex:	.res 2
half:	.res 1
stl:	.res 1
sth:	.res 1
vec:	.res 2
	.segment "LOADADDR"
	.word $0801
	.segment "EXEHDR"
	.word $080B, 10
	.byte $9E,"2064",0,0,0,0,0,0
	.segment "STARTUP"
	sei
	cld
	ldx #$ff
	txs
	stz CTRL
	lda #<irq
	sta $0314
	lda #>irq
	sta $0315
	lda #<$9F00
	sta sp
	lda #>$9F00
	sta sp+1
	lda #<__ASSET_LOAD__
	sta p
	lda #>__ASSET_LOAD__
	sta p+1
	stz q
	ldx #3
@bank:	stx 0
	lda #$a0
	sta q+1
	ldy #0
@c:	lda (p),y
	sta (q),y
	iny
	bne @c
	inc p+1
	lda p+1
	cmp #$9f
	beq @all
	inc q+1
	lda q+1
	cmp #$c0
	bne @c
	inx
	bra @bank
@all:	lda #1
	sta 0
	lda #<__BSS_RUN__
	sta p
	lda #>__BSS_RUN__
	sta p+1
	ldx #>__BSS_SIZE__
	inx
	lda #0
	tay
@z:	sta (p),y
	iny
	bne @z
	inc p+1
	dex
	bne @z
	stz $9F0E		; no interrupts from the two timers chips
	lda #$7f
	sta $9F0E
	sta $9F1E
	stz _tick
	stz _tick+1
	stz _lines
	lda #1
	sta $9F26		; only the one of the picture
	sta $9F27
	cli
	jmp _main

	.bss
_l_x:	.res 60			; the road, two lines each: place and stripe
_l_h:	.res 60
_l_v:	.res 60
_depth:	.res 160
sq_l=$B000			; the same in the banks 1 and 2
sq_h=$B200
sn_l=$B400
sn_h=$B600
_hgt=$B800
_st_lo=$BA00
_st_hi=$BB00
list=$BC00			; only in bank 1

	.code
; ---- 60 times a second, and at every second line of the road
irq:	lda $9F27
	lsr
	bcs vsync
	lsr
	bcc out
	ldx line
	lda _l_x,x
	sta $9F30
	lda _l_h,x
	sta $9F31
	lda _l_v,x
	sta $9F32
	inx
	stx line
	cpx _lines
	bcs last
	lda $9F28
	adc #4			; carry is clear
	sta $9F28
last:	lda #2
	sta $9F27
out:	ply
	plx
	pla
	rti
vsync:	inc _tick
	bne :+
	inc _tick+1
:	lda _lines
	beq :+
	lda _l_x
	sta $9F30
	lda _l_h
	sta $9F31
	lda _l_v
	sta $9F32
	lda #1
	sta line
	lda #2
	sta $9F28
	lda #$83
	sta $9F26
:	lda #3
	sta $9F27
	bra out

_now:	ldx _tick+1
	lda _tick
	cpx _tick+1
	bne _now
	rts

; ---- void unpack(src): from the packed data (in the memory banks from 3 on) to video memory at sa * 32, cx bytes
_unpack:
	sec
	sbc #<__ASSET_LOAD__
	sta p
	txa
	sbc #>__ASSET_LOAD__
	pha
	and #$1f
	ora #$a0
	sta p+1
	pla
	lsr
	lsr
	lsr
	lsr
	lsr
	clc
	adc #3
	sta 0
	stz CTRL
	lda _sa
	sta t
	lda _sa+1
	sta t+1
	stz dl
	ldx #3
:	lsr t+1
	ror t
	ror dl
	dex
	bne :-
	lda t
	sta dm
	lda t+1
	sta dh
	lda dl
	sta AL
	lda dm
	sta AM
	lda dh
	ora #$10
	sta AH
	lda _cx			; length
	sta q
	lda _cx+1
	sta q+1
@next:	lda q
	ora q+1
	beq @done
	jsr get
	bmi @far
	cmp #64
	bcs @near
	inc
	tax
	jsr less
@l:	jsr get
	sta D0
	dex
	bne @l
	bra @next
@near:	and #63
	adc #1			; and the carry: 2
	sta cnt
	jsr get
	sta t
	stz t+1
	bra @copy
@far:	and #127
	clc
	adc #3
	sta cnt
	jsr get
	sta t
	jsr get
	sta t+1
@copy:	inc CTRL		; the second port reads at place - back
	lda dl
	sec
	sbc t
	sta AL
	lda dm
	sbc t+1
	sta AM
	lda dh
	sbc #0
	and #1
	ora #$10
	sta AH
	stz CTRL
	ldx cnt
	jsr less
@m:	lda D1
	sta D0
	dex
	bne @m
	bra @next
@done:	lda #1
	sta 0
	rts
get:	lda (p)
	inc p
	bne @x
	inc p+1
	pha
	lda p+1
	cmp #$c0
	bne :+
	lda #$a0
	sta p+1
	inc 0
:	pla
@x:	cmp #0
	rts
less:	stx cnt			; the place goes on by x, the rest gets less
	txa
	clc
	adc dl
	sta dl
	bcc :+
	inc dm
	bne :+
	inc dh
:	lda q
	sec
	sbc cnt
	sta q
	bcs :+
	dec q+1
:	rts

; void store(bank), void fetch(bank): cx bytes between video memory at sa * 32 and a bank
_store:	clc
	bra :+
_fetch:	sec
:	sta 0
	php
	lda _cx+1
	pha
	stz _cx+1
	jsr place
	pla
	sta _cx+1
	stz p
	lda #$a0
	sta p+1
	ldx _cx+1
	inx
	ldy #0
	plp
	bcs @f
@s:	lda D0
	sta (p),y
	iny
	bne @s
	inc p+1
	dex
	bne @s
	bra @e
@f:	lda (p),y
	sta D0
	iny
	bne @f
	inc p+1
	dex
	bne @f
@e:	lda #1
	sta 0
	rts

; void clear(void): cx bytes (in steps of 256) of 0 from sa on
_clear:	jsr place
	ldy _cx+1
	ldx #0
:	stz D0
	inx
	bne :-
	dey
	bne :-
	rts

place:	stz CTRL
	lda _sa+1
	lsr
	lsr
	lsr
	ora #$10
	sta AH
	lda _sa+1
	sta t
	lda _sa
	asl
	asl
	asl
	asl
	asl
	sta AL
	lda _sa
	ldx #3
:	lsr t
	ror
	dex
	bne :-
	sta AM
	rts

; ---- tables of squares: a*b = sq(a+b) - sq(a-b)
_squares:
	stz p
	stz p+1			; i*i/4 = sum of i/2
	stz q
	stz q+1
	ldx #0
@a:	; q = i, p = value
	ldy q+1
	bne @hi
	lda p
	sta sq_l,x
	lda p+1
	sta sq_h,x
	bra @b
@hi:	lda p
	sta sq_l+256,x
	lda p+1
	sta sq_h+256,x
@b:	inx
	inc q
	bne :+
	inc q+1
:	lda q+1
	lsr
	sta t
	lda q
	ror
	clc
	adc p
	sta p
	lda t
	adc p+1
	sta p+1
	lda q+1
	cmp #2
	bne @a
	; sn(i) = sq(|i-255|)
	ldx #0
@c:	txa
	eor #$ff
	tay			; 255-x
	lda sq_l,y
	sta sn_l,x
	lda sq_h,y
	sta sn_h,x
	lda sq_l+1,x		; i=256+x: x+1
	sta sn_l+256,x
	lda sq_h+1,x
	sta sn_h+256,x
	inx
	bne @c
	rts

; int smul(a in cx, both signed 8 bits, b in a)
_smul:	sta t
	eor _cx
	sta t+1
	lda t
	bpl :+
	eor #$ff
	inc
:	tay
	lda _cx
	bpl :+
	eor #$ff
	inc
:	jsr factor
	lda (a0),y
	sec
	sbc (a1),y
	pha
	lda (b0),y
	sbc (b1),y
	tax
	pla
	bit t+1
	bpl :+
	eor #$ff
	clc
	adc #1
	pha
	txa
	eor #$ff
	adc #0
	tax
	pla
:	rts
; the four pointers for products with a: lda (a0),y - (a1),y is the low half, (b0) - (b1) the high one
factor:	sta a0
	sta b0
	eor #$ff
	sta a1
	sta b1
	lda #>sq_l
	sta a0+1
	lda #>sq_h
	sta b0+1
	lda #>sn_l
	sta a1+1
	lda #>sn_h
	sta b1+1
	rts

; ---- sprites: a list in memory, sent at once
_spr_go:	lda #<list
	sta p
	lda #>list
	sta p+1
	rts
_spr:	lda _sa
	sta (p)
	ldy #1
	lda _sa+1
	sta (p),y
	iny
	lda _sx
	sta (p),y
	iny
	lda _sx+1
	sta (p),y
	iny
	lda _sy
	sta (p),y
	iny
	lda _sy+1
	sta (p),y
	iny
	lda _sz
	sta (p),y
	iny
	lda _sf
	sta (p),y
	lda p
	clc
	adc #8
	sta p
	bcc :+
	inc p+1
:	rts
_spr_end:	; the rest is switched off
	lda p+1
	cmp #>list+4
	bcs @send
	ldy #6
@o:	lda #0
	sta (p),y
	lda p
	clc
	adc #8
	sta p
	bcc @o
	inc p+1
	lda p+1
	cmp #>list+4
	bcc @o
@send:	stz CTRL
	stz AL
	lda #$fc
	sta AM
	lda #$11
	sta AH
	ldx #0
@1:	lda list,x
	sta D0
	inx
	bne @1
@2:	lda list+256,x
	sta D0
	inx
	bne @2
@3:	lda list+512,x
	sta D0
	inx
	bne @3
@4:	lda list+768,x
	sta D0
	inx
	bne @4
	rts

; ---- the land: 112 lines, every point fetched by the video chip's turning help, four written at once
_ground:
	lda _vc
	bpl :+
	eor #$ff
	inc
:	jsr factor
	ldx #7			; the pointers of the cosine to a second set
:	lda a0,x
	sta gc,x
	dex
	bpl :-
	lda _vs
	bpl :+
	eor #$ff
	inc
:	jsr factor
	stz CTRL
	stz AL
	lda _base
	sta AM
	lda _base+1
	ora #$30
	sta AH
	lda #$04		; DCSEL 2
	sta CTRL
	lda #$63		; turning, the four-byte store filled by reading and used for writing
	sta $9F29
	lda _sf			; tiles
	sta $9F2A
	lda _sz			; map, 32 by 32
	ora #2
	sta $9F2B
	stz $9F2C
	lda #111
	sta cnt
@line:	ldx cnt
	ldy far,x		; far: 255 to 13
	lda (gc),y
	sec
	sbc (gc+4),y
	sta mc
	lda (gc+2),y
	sbc (gc+6),y
	sta mc+1
	lda (a0),y
	sec
	sbc (a1),y
	sta ms
	lda (b0),y
	sbc (b1),y
	sta ms+1
	bit _vc
	bpl :+
	ldx #mc
	jsr neg
:	bit _vs
	bpl :+
	ldx #ms
	jsr neg
:	; one point to the right: (-sine, cosine) / 64
	lda #$06		; DCSEL 3
	sta CTRL
	lda #0
	sec
	sbc ms
	sta t
	lda #0
	sbc ms+1
	ldx #0
	jsr by64
	lda mc
	sta t
	lda mc+1
	ldx #2
	jsr by64
	; the left end: viewer + (cosine + sine, sine - cosine) * 5/4
	lda #$08		; DCSEL 4
	sta CTRL
	clc
	lda mc
	adc ms
	sta t
	lda mc+1
	adc ms+1
	ldx #0
	jsr start
	sta $9F29
	stz $9F2A
	sty r
	sec
	lda ms
	sbc mc
	sta t
	lda ms+1
	sbc mc+1
	ldx #2
	jsr start
	sta $9F2B
	stz $9F2C
	lda #$0A		; DCSEL 5
	sta CTRL
	lda r
	sta $9F29
	sty $9F2A
	lda #$04
	sta CTRL
	stz $9F2C
	ldx #10
@8:	.repeat 8
	lda D1
	lda D1
	lda D1
	lda D1
	stz D0
	.endrepeat
	dex
	bne @8
	dec cnt
	bmi :+
	jmp @line
:	lda #$04
	sta CTRL
	stz $9F29
	stz CTRL
	rts
neg:	lda #0
	sec
	sbc 0,x
	sta 0,x
	lda #0
	sbc 1,x
	sta 1,x
	rts
by64:	; a:t / 64 = * 4 / 256, 15 bits with sign
	sta t+1
	rol
	stz q
	bcc :+
	dec q
:	asl t
	rol t+1
	rol q
	asl t
	rol t+1
	rol q
	lda t+1
	sta $9F29,x
	lda q
	and #$7f
	sta $9F2A,x
	rts
start:	; a:t + a quarter + viewer: whole part in a, rest in y
	sta t+1
	cmp #$80
	ror
	sta q+1
	lda t
	ror
	sta q
	lda q+1
	cmp #$80
	ror
	sta q+1
	lda q
	ror
	clc
	adc t
	sta t
	lda q+1
	adc t+1
	sta t+1
	lda t
	clc
	adc _cx,x
	tay
	lda t+1
	adc _cx+1,x
	rts
	.rodata
far:	.repeat 112,i
	.byte 5610/(133-i)
	.endrepeat
	.code

; ---- the walls: 4096 points at 0 to 0x15000 with the colours of each, and once more, darker, behind it
_walls_in:
	stz t			; darker: 0x40
@again:	stz p
	stz CTRL
	stz AL
	bit t
	bvs @2
	lda #$50
	bra :+
@2:	lda #$60
:	sta AM
	lda #$11
	sta AH
	inc CTRL
	stz AL
	stz AM
	lda #$10
	sta AH
	ldx #0			; pages; four to each wall
	ldy #0
@l:	txa
	and #$0c
	asl
	asl
	ora #$80
	ora t
	ora D1
	sta D0
	iny
	bne @l
	inx
	cpx #16
	bne @l
	lda t
	eor #$40
	sta t
	bne @again
	stz CTRL
	rts

; ---- the maze: 160 rays, walls with pictures. The place to draw is base
_rays:
	; ceiling and floor first, four points at once
	lda #$04
	sta CTRL
	lda #$40
	sta $9F29
	stz $9F2C
	stz cnt
	stz t			; row * 320
	stz t+1
@row:	lda #$0c		; DCSEL 6
	sta CTRL
	ldx cnt
	lda shade,x
	sta $9F29
	sta $9F2A
	sta $9F2B
	sta $9F2C
	stz CTRL
	lda t
	sta AL
	lda t+1
	clc
	adc _base
	sta AM
	lda _base+1
	adc #0
	ora #$30
	sta AH
	ldx #5
@f:	.repeat 8
	stz D0
	.endrepeat
	dex
	bne @f
	lda t
	clc
	adc #$40
	sta t
	lda t+1
	adc #1
	sta t+1
	inc cnt
	lda cnt
	cmp #96
	bne @row
	lda #$04
	sta CTRL
	lda #$03		; turning only
	sta $9F29
	lda #$A8		; the tiles at 0x15000
	sta $9F2A
	lda #$BA		; the map at 0x17000, 32 by 32
	sta $9F2B
	lda #$06
	sta CTRL
	stz $9F29		; nothing sideways
	stz $9F2A
	stz col
ray:	; direction = yaw + column - 80
	lda _yaw
	clc
	adc col
	tax
	lda _yaw+1
	adc #0
	tay
	txa
	sec
	sbc #80
	sta ang
	tya
	sbc #0
	and #3
	sta quad
	lsr
	bcc :+
	lda ang			; every second quarter the other way round
	tax
	eor #$ff
	inc
	bra :++
:	lda ang
	eor #$ff
	inc
	tax
	lda ang
:	; a: place of the sine, x: of the cosine (0 stands for 256 where the other one is 0)
	tay
	bne :+
	cpx #0
	bne :+
	; exactly along an axis
	lda quad
	lsr
	bcs @ax
	; sine 0, cosine 1
	jsr one_x
	bra @have
@ax:	jsr one_y
	bra @have
:	lda _ray_lo,y
	sta ey
	lda _ray_hi,y
	sta ey+1
	lda _sinq,y
	sta si
	lda _ray_lo,x
	sta ex
	lda _ray_hi,x
	sta ex+1
	lda _sinq,x
	sta co
@have:	; steps
	lda quad
	beq @xp
	cmp #3
	beq @xp
	lda #$ff
	sta gx
	lda _cx			; way to the first edge: the rest of the place
	bra :+
@xp:	lda #1
	sta gx
	lda _cx
	eor #$ff
:	jsr factor
	ldx #ex
	jsr part
	sta wx
	sty wx+1
	lda quad
	cmp #2
	bcc @yp
	lda #$f0
	sta gy
	lda _cy
	bra :+
@yp:	lda #$10
	sta gy
	lda _cy
	eor #$ff
:	jsr factor
	ldx #ey
	jsr part
	sta wy
	sty wy+1
	lda _cy+1
	asl
	asl
	asl
	asl
	ora _cx+1
	tax
@go:	lda wx
	cmp wy
	lda wx+1
	sbc wy+1
	bcs @y
	txa
	clc
	adc gx
	tax
	lda _maze,x
	bne @hitx
	lda wx
	clc
	adc ex
	sta wx
	lda wx+1
	adc ex+1
	sta wx+1
	bra @go
@y:	txa
	clc
	adc gy
	tax
	lda _maze,x
	bne @hity
	lda wy
	clc
	adc ey
	sta wy
	lda wy+1
	adc ey+1
	sta wy+1
	bra @go
@hitx:	dec
	lsr
	ror
	ror
	ror
	sta tex
	lda wx
	sta way
	lda wx+1
	sta way+1
	lda si
	jsr factor
	jsr low
	bit quad		; sine is less than 0 in the quarters 2 and 3
	ldx quad
	cpx #2
	bcc :+
	eor #$ff
	inc
:	clc
	adc _cy
	bra @u
@hity:	dec
	lsr
	ror
	ror
	ror
	ora #$80
	sta tex
	lda wy
	sta way
	lda wy+1
	sta way+1
	lda co
	jsr factor
	jsr low
	ldx quad
	beq :+
	cpx #3
	beq :+
	eor #$ff
	inc
:	clc
	adc _cx
@u:	lsr			; one of 32 columns
	lsr
	lsr
	ora tex
	sta tex
	; straight distance
	ldx col
	lda _fish,x
	beq :+
	jsr factor
	ldx #way
	jsr part
	sta way
	sty way+1
:	lsr way+1		; / 8
	ror way
	lsr way+1
	ror way
	lsr way+1
	ror way
	ldx way
	lda way+1
	beq :++
	cmp #2
	bcc :+
	ldx #255
:	lda _hgt+256,x
	bra :++
:	lda _hgt,x
:	sta half
	lda way+1		; for the figures: distance / 16
	lsr
	lda way
	ror
	ldx col
	sta _depth,x
	ldy half
	lda _st_lo,y
	sta stl
	lda _st_hi,y
	sta sth
	tya
	cmp #48
	bcc @small
	beq @small
	; higher than the picture: starts inside the wall
	sec
	sbc #48
	tay
	lda stl
	jsr factor
	lda (a0),y
	sec
	sbc (a1),y
	sta t
	lda (b0),y
	sbc (b1),y
	sta t+1
	lda sth
	beq :+
	jsr factor
	lda (a0),y
	sec
	sbc (a1),y
	clc
	adc t+1
	sta t+1
:	ldx #0			; first row
	lda #96
	bra @draw
@small:	lda #48
	sec
	sbc half
	tax
	stz t
	stz t+1
	lda half
	asl
@draw:	; a: rows, x: first row
	pha
	lda #$06		; DCSEL 3: the way from point to point
	sta CTRL
	lda stl
	asl
	sta $9F2B
	lda sth
	rol
	sta $9F2C
	lda #$08		; DCSEL 4: the first point
	sta CTRL
	lda tex
	sta $9F29
	stz $9F2A
	lda t+1
	sta $9F2B
	stz $9F2C
	lda #$0A		; DCSEL 5: its fraction
	sta CTRL
	lda t
	sta $9F2A
	lda row_l,x
	clc
	adc col
	sta AL
	lda row_h,x
	adc _base
	sta AM
	lda _base+1
	adc #0
	ora #$e0
	sta AH
	plx
	lda jmp_l,x
	sta vec
	lda jmp_h,x
	sta vec+1
	jmp (vec)
back:	inc col
	lda col
	cmp #160
	beq :+
	jmp ray
:	lda #$04
	sta CTRL
	stz $9F29
	stz CTRL
	rts
one_x:	lda #255
	sta co
	stz si
	stz ex
	lda #1
	sta ex+1
	stz ey
	lda #$70
	sta ey+1
	rts
one_y:	lda #255
	sta si
	stz co
	stz ey
	lda #1
	sta ey+1
	stz ex
	lda #$70
	sta ex+1
	rts
; y:a = (word at x) * factor / 256
part:	ldy 0,x
	lda (b0),y
	sec
	sbc (b1),y
	; (the lower half counts less than 1)
	sta t
	ldy 1,x
	lda (a0),y
	sec
	sbc (a1),y
	pha
	lda (b0),y
	sbc (b1),y
	tay
	pla
	clc
	adc t
	bcc :+
	iny
:	rts
; a = way * factor / 256, only the lowest 8 bits
low:	ldy way
	lda (b0),y
	sec
	sbc (b1),y
	sta t
	ldy way+1
	lda (a0),y
	sec
	sbc (a1),y
	clc
	adc t
	rts
	.code
wall:	.repeat 96
	lda D1
	sta D0
	.endrepeat
	jmp back
	.rodata
jmp_l:	.repeat 97,i
	.byte <(wall+(96-i)*6)
	.endrepeat
jmp_h:	.repeat 97,i
	.byte >(wall+(96-i)*6)
	.endrepeat
row_l:	.repeat 48,i
	.byte <(i*320)
	.endrepeat
row_h:	.repeat 48,i
	.byte >(i*320)
	.endrepeat
shade:	.repeat 48,i
	.byte 16+i/3
	.endrepeat
	.repeat 48,i
	.byte 32+i/3
	.endrepeat
	.code
