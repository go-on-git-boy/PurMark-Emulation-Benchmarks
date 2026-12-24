; fast.s : start of the program, and the parts that have to be quick. For the Apple II with 48 KB, by itself on the machine: no interrupts, no clock, no ROM
	.macpack longbranch
	.export _smul, _umul, _line, _clear, _road, _plot, _figure, _gone, _rays, _show, _thing, _click, _pause, _wipe, _put
	.exportzp _cx, _x0, _y0, _x1, _y1, _page, _src, _wide, _high, _vc, _px, _pz, _yaw, _curve, _stripe, _pitch
	.export _depth, _place, __STARTUP__ : absolute = 1
	.import _main, _sine, _sq_l, _sq_h, _maze, _ray_lo, _ray_hi, _near, _far, _fish, _adr_l, _adr_h, _col7, _bit7, _race_w, _race_k, _race_z, _men, _font
	.import __BSS_RUN__, __BSS_SIZE__
	.importzp sp
HIGH=168			; lines of the picture; below them the name of the scene
ROAD=72				; first line of the road
	.zeropage
_cx:	.res 2
_x0:	.res 1
_y0:	.res 1
_x1:	.res 1
_y1:	.res 1
_page:	.res 1			; the page that is drawn: 0 at $2000, $60 at $4000
_src:	.res 2
_wide:	.res 1
_high:	.res 1
_pitch:	.res 1
_vc:	.res 1
_px:	.res 2
_pz:	.res 2
_yaw:	.res 2
_curve:	.res 2
_stripe: .res 1
p:	.res 2
q:	.res 2
mbit:	.res 1
dx:	.res 1
dy:	.res 1
err:	.res 1
cnt:	.res 1
t:	.res 1
u:	.res 1
m0:	.res 2
wx:	.res 2
wy:	.res 2
ex:	.res 2
ey:	.res 2
gx:	.res 1
gy:	.res 1
six:	.res 1
siy:	.res 1
col:	.res 1
ang:	.res 2
side:	.res 1
t2x:	.res 1
t2y:	.res 1

	.segment "STARTUP"
	sei
	cld
	ldx #$ff
	txs
	sta $c000		; what later models have besides: off
	sta $c00c
	lda $c05f
	lda $c050		; graphics, whole screen, page 1, fine
	lda $c052
	lda $c054
	lda $c057
	ldy #<__BSS_RUN__
	lda #>__BSS_RUN__
	sta p+1
	lda #0
	sta p
@z:	sta (p),y
	iny
	bne @z
	inc p+1
	ldx p+1
	cpx #$c0
	bne @z
	tax
@y:	sta 0,x
	inx
	bne @y
	lda #>$0900		; the stack of the C part: $0800 to $08ff
	sta sp+1
	jmp _main
	.code

; void click(period in x, length in a): the loudspeaker, length * period * 5 cycles
_click:	sta cnt
	ldy _vc
@l:	ldx _vc
@w:	dex
	bne @w
	bit $c030
	dec cnt
	bne @l
	rts
; void pause(n): n / 100 seconds
_pause:	tay
	beq @r
@l:	ldx #8
@o:	lda #181
@w:	sec
	sbc #1
	bne @w
	dex
	bne @o
	dey
	bne @l
@r:	rts

; void show(void): the page that was drawn comes on the screen, the other one is drawn next
_show:	lda _page
	beq :+
	lda $c055
	bne @n
	beq @n
:	lda $c054
@n:	lda _page
	eor #$60
	sta _page
	rts

; void wipe(void): both pages empty
_wipe:	lda #$20
	sta p+1
	lda #0
	sta p
	tay
@l:	sta (p),y
	iny
	bne @l
	inc p+1
	ldx p+1
	cpx #$60
	bne @l
	rts

; void put(sign): the sign at column x0, line y0; one column on
_put:	sec
	sbc #32
	sta p
	lda #0
	asl p
	asl p
	rol
	asl p
	rol
	sta p+1
	lda p
	clc
	adc #<_font
	sta q
	lda p+1
	adc #>_font
	sta q+1
	ldy #0
@l:	sty t
	tya
	clc
	adc _y0
	tax
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	lda (q),y
	ldy _x0
	sta (p),y
	ldy t
	iny
	cpy #8
	bne @l
	inc _x0
	rts

; ---- the picture from top to bottom, one column: a chain of stores for each page. Column in x, colour in a
; run: from line y down to the place where an rts was set (stop)
	.macro chain base
	.repeat HIGH,i
	sta base+(i&7)*$400+((i>>3)&7)*$80+(i>>6)*$28,x
	.endrep
	rts
	.endmacro
chain1:	chain $2000
chain2:	chain $4000
	.rodata
	.align 256
ch1_l:	.repeat HIGH+1,i
	.byte <(chain1+i*3)
	.endrep
ch1_h:	.repeat HIGH+1,i
	.byte >(chain1+i*3)
	.endrep
	.align 256
ch2_l:	.repeat HIGH+1,i
	.byte <(chain2+i*3)
	.endrep
ch2_h:	.repeat HIGH+1,i
	.byte >(chain2+i*3)
	.endrep
	.code

; void clear(void)
_clear:	ldx #39
	lda _page
	bne @b
@a:	lda #0
	jsr chain1
	dex
	bpl @a
	rts
@b:	lda #0
	jsr chain2
	dex
	bpl @b
	rts

; ---- void line(void): from x0,y0 to x1,y1; x is 0 to 255
_line:	lda _x1
	sec
	sbc _x0
	bcs :+
	lda _x1			; from left to right
	ldx _x0
	sta _x0
	stx _x1
	lda _y1
	ldx _y0
	sta _y0
	stx _y1
	lda _x1
	sec
	sbc _x0
:	sta dx
	ldx #$e8		; inx
	lda _y1
	sec
	sbc _y0
	bcs :+
	eor #$ff
	adc #1
	ldx #$ca		; dex
:	sta dy
	stx @i1
	stx @i2
	ldx _x0
	ldy _col7,x
	lda _bit7,x
	sta mbit
	ldx _y0
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	lda dy
	cmp dx
	bcs @steep
	lda dx
	sta cnt
	inc cnt
	lsr
	sta err
@l:	lda mbit
	ora (p),y
	sta (p),y
	asl mbit
	bpl :+
	lda #1
	sta mbit
	iny
:	lda err
	sec
	sbc dy
	bcs @n
	adc dx
	sta err
@i1:	inx
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	dec cnt
	bne @l
	rts
@n:	sta err
	dec cnt
	bne @l
	rts
@steep:	lda dy
	sta cnt
	inc cnt
	lsr
	sta err
@s:	lda mbit
	ora (p),y
	sta (p),y
@i2:	inx
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	lda err
	sec
	sbc dx
	bcs @k
	adc dy
	sta err
	asl mbit
	bpl :+
	lda #1
	sta mbit
	iny
:	dec cnt
	bne @s
	rts
@k:	sta err
	dec cnt
	bne @s
	rts

; ---- RACE. void road(void): 96 lines from the front to the back; curve bends it. place: its middle in each line, in pairs of points (0 to 139)
	.bss
_place:	.res 96
_depth:	.res 32
	.zeropage
mid:	.res 3
bend:	.res 3
csx:	.res 1
lcol:	.res 1
lbyte:	.res 1
rcol:	.res 1
rbyte:	.res 1
grs:	.res 1
grt:	.res 1
row:	.res 1
half:	.res 1
	.code
_road:	ldx #6			; the lines above the road, where far things stand
@ab:	lda _adr_l+ROAD-7,x
	sta p
	lda _adr_h+ROAD-7,x
	eor _page
	sta p+1
	ldy #39
@ac:	lda #$2a
	sta (p),y
	dey
	lda #$55
	sta (p),y
	dey
	bpl @ac
	dex
	bne @ab
	lda #0
	sta mid
	sta mid+1
	sta bend
	sta bend+1
	sta bend+2
	sta csx
	lda _curve+1
	bpl :+
	dec csx
:	lda #70
	sta mid+2
	ldx #95
@row:	stx row
	lda bend		; the bend grows on the way to the back
	clc
	adc _curve
	sta bend
	lda bend+1
	adc _curve+1
	sta bend+1
	lda bend+2
	adc csx
	sta bend+2
	lda mid
	clc
	adc bend
	sta mid
	lda mid+1
	adc bend+1
	sta mid+1
	lda mid+2
	adc bend+2
	sta mid+2
	sta _place,x
	lda _adr_l+ROAD,x
	sta p
	lda _adr_h+ROAD,x
	eor _page
	sta p+1
	lda _race_z,x		; the stripe
	clc
	adc _stripe
	and #8
	lsr
	lsr
	lsr
	tay
	lda grass0,y
	sta grs
	lda grass1,y
	sta grt
	lda _race_w,x
	sta half
	lda curb0,y
	sta u
	lda mid+2		; left edge
	sec
	sbc half
	bcs :+
	lda #0
:	tax
	ldy col2,x
	sty lcol
	lda sub2,x
	tax
	tya
	lsr
	lda grs
	bcc :+
	lda grt
:	eor u
	and below,x
	eor u			; below the place: grass, above: edge
	sta lbyte
	lda mid+2		; right edge
	clc
	adc half
	bcs :+
	cmp #140
	bcc :++
:	lda #139
:	tax
	ldy col2,x
	sty rcol
	lda sub2,x
	tax
	tya
	lsr
	lda grs
	bcc :+
	lda grt
:	eor u
	and above,x
	eor u
	sta rbyte
	ldy #39
	cpy rcol
	beq @r
@rl:	lda grt
	sta (p),y
	dey
	cpy rcol
	beq @r
	lda grs
	sta (p),y
	dey
	cpy rcol
	bne @rl
@r:	lda rbyte
	sta (p),y
	dey
	jmi @next
	ldx row
	lda _race_k,x
	beq @tar
	cpy lcol
	beq @lft
	jcc @next
	lda u
	sta (p),y
	dey
	jmi @next
	lda _race_k,x
	lsr
	beq @tar
	cpy lcol
	beq @lft
	bcc @next
	lda u
	sta (p),y
	dey
	bmi @next
@tar:	cpy lcol
	beq @lft
	bcc @lft1
	lda #0
@t:	sta (p),y
	dey
	cpy lcol
	bne @t
@lft:	lda _race_k,x		; the edge on the left again
	beq @l1
	iny
	lda u
	sta (p),y
	dey
	lda _race_k,x
	lsr
	beq @l1
	iny
	iny
	lda u
	sta (p),y
	dey
	dey
@l1:	lda lbyte
	sta (p),y
	dey
	bmi @mid
	tya
	lsr
	bcc @even
@ll:	lda grt
	sta (p),y
	dey
@even:	lda grs
	sta (p),y
	dey
	bpl @ll
	bmi @mid
@lft1:	; both edges in one byte: far away
	jmp @l1
@mid:	ldx row			; the line in the middle
	lda _race_z,x
	clc
	adc _stripe
	and #8
	beq @next
	ldy _place,x
	lda col2,y
	sta t
	lda sub2,y
	tay
	lda dots,y
	cpx #40
	bcc :+
	lda dots2,y
	cpx #70
	bcc :+
	lda dots3,y
:	ldy t
	sta (p),y
@next:	ldx row
	dex
	bmi :+
	jmp @row
:	rts
	.rodata
grass0:	.byte $2a,$08
grass1:	.byte $55,$11
curb0:	.byte $7f,$00
below:	.byte $00,$01,$03,$07,$0f,$1f,$3f
above:	.byte $7e,$7c,$78,$70,$60,$40,$00
dots:	.byte 1,2,4,8,$10,$20,$40
dots2:	.byte 3,3,6,$0c,$18,$30,$60
dots3:	.byte $0f,$0f,$0f,$1e,$3c,$78,$78
col2:	.repeat 140,i
	.byte i*2/7
	.endrep
sub2:	.repeat 140,i
	.byte i*2 .mod 7
	.endrep
	.code

; void plot(void): a picture from src at column x0, line y0; wide columns of it are to be seen, high lines, pitch bytes a line; two bytes for a column: what stays, what comes
_plot:	lda _src
	sta @a+1
	lda _src+1
	sta @a+2
@row:	lda @a+1
	clc
	adc #1
	sta @b+1
	lda @a+2
	adc #0
	sta @b+2
	ldx _y0
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	ldy _x0
	ldx _wide
	stx cnt
	ldx #0
@l:	lda (p),y
@a:	and $ffff,x
@b:	ora $ffff,x
	sta (p),y
	inx
	inx
	iny
	dec cnt
	bne @l
	lda @a+1
	clc
	adc _pitch
	sta @a+1
	bcc :+
	inc @a+2
:	inc _y0
	dec _high
	bne @row
	rts

; ---- CROWD. void figure(void): 16 lines of 3 columns from src at place x0, line y0. void gone(void): nothing there again
_figure:
	lda _src
	sta @a+1
	sta @b+1
	sta @c+1
	lda _src+1
	sta @a+2
	sta @b+2
	sta @c+2
	ldx _x0
	lda _col7,x
	sta col
	lda #16
	sta cnt
	ldx #0
@row:	ldy _y0
	lda _adr_l,y
	sta p
	lda _adr_h,y
	eor _page
	sta p+1
	inc _y0
	ldy col
	lda (p),y
@a:	ora $ffff,x
	sta (p),y
	inx
	iny
	lda (p),y
@b:	ora $ffff,x
	sta (p),y
	inx
	iny
	lda (p),y
@c:	ora $ffff,x
	sta (p),y
	inx
	iny
	dec cnt
	bne @row
	rts
_gone:	ldx _x0
	lda _col7,x
	sta col
	ldx _y0
	lda #16
	sta cnt
@l:	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	ldy col
	lda #0
	sta (p),y
	iny
	sta (p),y
	iny
	sta (p),y
	inx
	dec cnt
	bne @l
	rts

; ---- a * b = sq(a + b) - sq(a - b)
; u16 umul(a in cx, b)
_umul:	ldx _cx
; x:a = a * x
mul:	stx t
	sta u
	sec
	sbc t
	bcs :+
	eor #$ff
	adc #1
:	tay
	lda u
	clc
	adc t
	tax
	bcs @h
	lda _sq_l,x
	sec
	sbc _sq_l,y
	pha
	lda _sq_h,x
	sbc _sq_h,y
	tax
	pla
	rts
@h:	lda _sq_l+256,x
	sbc _sq_l,y
	pha
	lda _sq_h+256,x
	sbc _sq_h,y
	tax
	pla
	rts
; s16 smul(a in cx, b): both with a sign
_smul:	tay
	eor _cx
	pha
	lda _cx
	bpl :+
	eor #$ff
	clc
	adc #1
:	tax
	tya
	bpl :+
	eor #$ff
	clc
	adc #1
:	jsr mul
	tay
	pla
	bpl :+
	tya
	eor #$ff
	clc
	adc #1
	tay
	txa
	eor #$ff
	adc #0
	tax
:	tya
	rts

; ---- BATTLE: 32 rays, each a strip of one byte
; y:a = (m0 word) * x / 256
scale:	stx dx
	lda m0
	jsr mul
	stx err
	lda m0+1
	ldx dx
	jsr mul
	clc
	adc err
	bcc :+
	inx
:	rts
_rays:	lda #0
	sta col
	lda _yaw		; 64 to the left
	sec
	sbc #64
	sta ang
	lda _yaw+1
	sbc #0
	and #3
	sta ang+1
ray:	; the quarter tells the directions
	lda ang+1
	lsr
	lda ang
	bcc :+
	eor #$ff		; 256 - ang
	clc
	adc #1
	beq @full
:	tay			; y: angle from the x axis (0..255), sine index
	lda _ray_lo,y		; 1 / sine: for y
	sta wy
	lda _ray_hi,y
	sta wy+1
	tya
	beq @full2
	eor #$ff
	clc
	adc #1
	tay
	lda _ray_lo,y
	sta wx
	lda _ray_hi,y
	sta wx+1
	jmp @dir
@full:	lda #0			; straight along y
	sta wy
	lda #1
	sta wy+1
	lda _ray_lo
	sta wx
	lda _ray_hi
	sta wx+1
	jmp @dir
@full2:	lda #0			; straight along x
	sta wx
	lda #1
	sta wx+1
@dir:	lda _px+1
	sta gx
	lda _pz+1
	sta gy
	ldx #1
	ldy _px
	lda ang+1		; quarters 1 and 2: x goes down
	beq :+
	cmp #3
	beq :+
	ldx #$ff
	bne @xs
:	tya
	eor #$ff
	tay
@xs:	stx six
	sty t2x
	ldx #16
	ldy _pz
	lda ang+1
	cmp #2
	bcc :+
	ldx #$f0
	bne @ys
:	tya
	eor #$ff
	tay
@ys:	stx siy
	sty t2y
	lda wx
	sta m0
	lda wx+1
	sta m0+1
	ldx t2x
	jsr scale
	sta ex
	stx ex+1
	lda wy
	sta m0
	lda wy+1
	sta m0+1
	ldx t2y
	jsr scale
	sta ey
	stx ey+1
	lda gy
	asl
	asl
	asl
	asl
	ora gx
	tay
@go:	lda ex
	cmp ey
	lda ex+1
	sbc ey+1
	bcs @yy
	tya			; next x
	clc
	adc six
	tay
	lda _maze,y
	bne @hx
	lda ex
	clc
	adc wx
	sta ex
	lda ex+1
	adc wx+1
	sta ex+1
	jmp @go
@yy:	tya
	clc
	adc siy
	tay
	lda _maze,y
	bne @hy
	lda ey
	clc
	adc wy
	sta ey
	lda ey+1
	adc wy+1
	sta ey+1
	jmp @go
@hx:	sta side
	lda ex
	sta m0
	lda ex+1
	sta m0+1
	lda #0
	beq @d
@hy:	sta side
	lda ey
	sta m0
	lda ey+1
	sta m0+1
	lda #2
@d:	sta err
	lda side
	asl
	asl
	ora err
	sta side
	ldy col
	ldx _fish,y
	jsr scale
	cpx #16
	bcc :+
	ldx #15
:	cpx #4
	bcs @far
	sta t
	txa
	lsr
	ror t
	lsr
	ror t
	ldx t
	lda _near,x
	bne @h
@far:	stx u
	lsr u
	ror
	lsr u
	ror
	lsr u
	ror
	lsr u
	ror
	tax
	lda _far,x
@h:	ldy col
	sta _depth,y		; half the height
; the strip: the sky down to line 80 - half, the wall, the ground
	sta t
	lda #80
	sec
	sbc t
	bcs :+
	lda #0
:	sta dx			; first line of the wall
	lda #160
	sec
	sbc dx
	sta dy			; first line of the ground
	lda col
	clc
	adc #4
	tax
	and #1
	ora side
	tay
	lda paint,y
	sta side
	lda soil-0,x
	sta u
	lda _page
	bne @two
	ldy dx
	lda ch1_l,y
	sta p
	sta @w1+1
	lda ch1_h,y
	sta p+1
	sta @w1+2
	ldy dy
	lda ch1_l,y
	sta q
	sta @g1+1
	lda ch1_h,y
	sta q+1
	sta @g1+2
	ldy #0
	lda #$60		; rts where the wall begins
	sta (p),y
	lda #0
	jsr chain1
	lda #$9d		; the store again
	sta (p),y
	lda #$60
	sta (q),y
	lda side
@w1:	jsr chain1
	lda #$9d
	sta (q),y
	lda u
@g1:	jsr chain1
	jmp @done
@two:	ldy dx
	lda ch2_l,y
	sta p
	sta @w2+1
	lda ch2_h,y
	sta p+1
	sta @w2+2
	ldy dy
	lda ch2_l,y
	sta q
	sta @g2+1
	lda ch2_h,y
	sta q+1
	sta @g2+2
	ldy #0
	lda #$60
	sta (p),y
	lda #0
	jsr chain2
	lda #$9d
	sta (p),y
	lda #$60
	sta (q),y
	lda side
@w2:	jsr chain2
	lda #$9d
	sta (q),y
	lda u
@g2:	jsr chain2
@done:	inc col
	lda ang
	clc
	adc #4
	sta ang
	bcc :+
	lda ang+1
	adc #0
	and #3
	sta ang+1
:	lda col
	cmp #32
	beq :+
	jmp ray
:	rts
	.rodata
paint:	.byte $aa,$d5,$aa,$d5, $55,$2a,$7f,$7f, $7f,$7f,$a2,$c4, $44,$22,$55,$2a	; type of the wall (1 to 3), side, column even or odd
soil:	.repeat 20
	.byte $08,$11
	.endrep
	.code

; void thing(void): one strip of a picture of 16 signs (src) at strip x0, from line y0 on, high lines, as high as wide says
_thing:	lda _x0
	clc
	adc #4
	sta col
	lda #0
	sta err
	sta u
@l:	ldx _y0
	cpx #160
	bcs @no
	lda _adr_l,x
	sta p
	lda _adr_h,x
	eor _page
	sta p+1
	ldy u
	lda (_src),y
	beq @no
	cmp #128
	bne :+
	lda #0
:	ldy col
	sta (p),y
@no:	inc _y0
	lda err
	clc
	adc #16
@e:	cmp _wide
	bcc @k
	sbc _wide
	inc u
	bne @e
@k:	sta err
	dec _high
	bne @l
	rts
