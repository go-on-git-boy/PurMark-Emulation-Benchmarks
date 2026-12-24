; fast.s : start of the program, interrupts, and the parts that have to be quick. For the BBC Micro, by itself on the machine
	.export _tick, _wait, _smul, _umul, _line, _clear, _fill, _plot, _erase, _rays, _figures, _show, _thing, _mode, _latch, _hush, _wipe
	.exportzp _cx, _x0, _y0, _x1, _y1, _page, _ras, _rasn, _rask, _src, _wide, _high, _song, _vc, _px, _pz, _yaw, _lane, _n
	.export _depth, _screen, __STARTUP__ : absolute = 1
	.import _main, _sine, _sq_l, _sq_h, _mask, _tune, _bass, _maze, _ray_lo, _ray_hi, _near, _far, _fish, _r_g, _r_c, _r_b
	.import __BSS_RUN__, __BSS_SIZE__
	.importzp sp
	.zeropage
_tick:	.res 2
_ras:	.res 2			; colours that change on the way down: first byte of the list, how many times, how many writes each time
_rasn:	.res 1
_rask:	.res 1
rasp:	.res 2
rasc:	.res 1
_song:	.res 1
beat:	.res 1
note:	.res 1
_cx:	.res 2
_x0:	.res 1
_y0:	.res 1
_x1:	.res 1
_y1:	.res 1
_page:	.res 1
_src:	.res 2
_wide:	.res 1
_high:	.res 1
_vc:	.res 1
_px:	.res 2
_pz:	.res 2
_yaw:	.res 2
_lane:	.res 1
_n:	.res 1
p:	.res 2
q:	.res 2
mbit:	.res 1
dx:	.res 1
dy:	.res 1
err:	.res 1
cnt:	.res 1
dir:	.res 1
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

	.segment "STARTUP"		; loaded to $2900 with everything else behind it; this part goes to $0300 first
	sei
	ldx #0
@me:	lda $2900,x
	sta $0300,x
	inx
	bne @me
	jmp @on
@on:
	cld
	ldx #$ff
	txs
	lda #$7f		; no interrupts from anything
	sta $fe4e
	sta $fe6e
	lda #0
	sta p
	sta q
	lda #$2a
	sta p+1
	lda #$04
	sta q+1
	ldx #9
	jsr @copy
	lda #$0e
	sta q+1
	ldx #76
	jsr @copy
	lda #$40		; rti: nothing comes from the disc any more
	sta $0d00
	lda #<irq
	sta $0204
	lda #>irq
	sta $0205
	lda #$ff
	sta $fe43		; port A out
	lda #$0f
	sta $fe42
	lda #$04
	sta $fe4c		; vertical sync: the rising edge of CA1
	lda #$40
	sta $fe4b		; timer 1 goes on by itself
	jmp begin
@copy:	ldy #0
@c:	lda (p),y
	sta (q),y
	iny
	bne @c
	inc p+1
	inc q+1
	dex
	bne @c
	rts

	.segment "ONCE"
begin:	ldy #<__BSS_RUN__
	lda #>__BSS_RUN__
	sta p+1
	lda #0
	sta p
@z:	sta (p),y
	iny
	bne @z
	inc p+1
	ldx p+1
	cpx #$52
	bne @z
	sta _tick
	sta _tick+1
	sta _rasn
	sta rasc
	sta _song
	lda #0
	sta sp
	lda #>$0400
	sta sp+1
	lda #$82		; vertical sync
	sta $fe4e
	cli
	jmp _main
	.code

; ---- 50 times a second, and at the lines where a colour changes
irq:	lda $fe4d
	and #2
	bne vsync
	bit $fe4d
	bvc other
	lda $fe44		; timer 1
	tya
	pha
	ldy #0
@w:	lda (rasp),y
	sta $fe21
	iny
	cpy _rask
	bne @w
	tya
	clc
	adc rasp
	sta rasp
	bcc :+
	inc rasp+1
:	pla
	tay
	dec rasc
	bne out
	lda #$40
	sta $fe4e
out:	lda $fc
	rti
other:	lda #$7f
	sta $fe4d
	sta $fe6d
	lda $fc
	rti
vsync:	sta $fe4d
	inc _tick
	bne :+
	inc _tick+1
:	lda _rasn
	beq @no
	sta rasc
	lda #<4588		; 72 lines later the picture begins
	sta $fe44
	lda #>4588
	sta $fe45
	lda #<510		; and then every 8 lines
	sta $fe46
	lda #>510
	sta $fe47
	lda _ras
	sta rasp
	lda _ras+1
	sta rasp+1
	lda #$c0
	sta $fe4e
@no:	txa
	pha
	tya
	pha
	lda _song
	beq :+
	jsr music
:	pla
	tay
	pla
	tax
	lda $fc
	rti

; ---- the sound chip: a byte
snd:	sta $fe4f
	lda #0
	sta $fe40
	nop
	nop
	nop
	nop
	lda #8
	sta $fe40
	rts
_hush:	sei
	lda #0
	sta _song
	sta beat
	lda #$9f
	jsr snd
	lda #$bf
	jsr snd
	lda #$df
	jsr snd
	lda #$ff
	jsr snd
	cli
	rts
; a tune: every 6 ticks the next note; voice 0 plays it, 1 the same a little later, 2 the bass, 3 the drums
music:	lda beat
	cmp #6
	bcc @soft
	lda #0
	sta beat
	inc note
	lda note
	and #31
	asl
	tax
	lda _tune,x
	and #15
	ora #$80
	jsr snd
	lda _tune+1,x
	jsr snd
	lda note
	sec
	sbc #3
	and #31
	asl
	tax
	lda _tune,x
	and #15
	ora #$a0
	jsr snd
	lda _tune+1,x
	jsr snd
	lda note
	lsr
	lsr
	and #7
	asl
	tax
	lda _bass,x
	and #15
	ora #$c0
	jsr snd
	lda _bass+1,x
	jsr snd
	lda note
	and #1
	beq :+
	lda #1
:	ora #$e4
	jsr snd
@soft:	lda beat		; the notes fade
	asl
	ora #$90
	jsr snd
	lda beat
	clc
	adc #5
	ora #$b0
	jsr snd
	lda beat
	lsr
	clc
	adc #2
	ora #$d0
	jsr snd
	lda beat
	asl
	clc
	adc #4
	sta t2
	lda note
	and #3
	eor #2
	beq :+
	lda #1
:	clc
	adc t2
	cmp #15
	bcc :+
	lda #15
:	ora #$f0
	jsr snd
	inc beat
	rts
	.zeropage
t2:	.res 1
	.code

; void wait(void): until the next vertical sync
_wait:	lda _tick
@w:	cmp _tick
	beq @w
	rts

; void latch(v): bits 0 to 2 the switch, bit 3 its new state
_latch:	sta $fe40
	rts

; void mode(p): 14 values for the 6845, then the video ULA, the size of the screen, colours until 0
_mode:	sta p
	stx p+1
	sei
	ldy #0
@r:	sty $fe00
	lda (p),y
	sta $fe01
	iny
	cpy #14
	bne @r
	lda (p),y
	sta $fe20
	iny
	lda (p),y
	sta $fe40
	iny
	lda (p),y
	sta $fe40
	iny
@c:	lda (p),y
	sta $fe21
	iny
	cpy #33
	bne @c
	cli
	rts

; void show(page): the picture from there on, from the next one on
_show:	ldx #12
	stx $fe00
	sta p
	lsr
	lsr
	lsr
	sta $fe01
	ldx #13
	stx $fe00
	lda p
	and #7
	lsr
	ror
	ror
	ror
	sta $fe01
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

; ---- void clear(page): 21 pages, for FLIGHT
_clear:	cmp #$69
	beq @b
	lda #0
	tax
@la:
	.repeat 21,i
	sta $5200+i*256,x
	.endrep
	inx
	beq @r
	jmp @la
@b:	lda #0
	tax
@lb:
	.repeat 21,i
	sta $6900+i*256,x
	.endrep
	inx
	beq @r
	jmp @lb
@r:	rts

; ---- void line(void): from x0,y0 to x1,y1; the picture is 256 wide, 32 lines of 256 bytes from page on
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
	lda #0
	sta p
	sta dir
	lda _y1
	sec
	sbc _y0
	bcs :+
	eor #$ff
	adc #1
	dec dir
:	sta dy
	lda _y0
	lsr
	lsr
	lsr
	clc
	adc _page
	sta p+1
	lda _x0
	and #7
	tax
	lda bits,x
	sta mbit
	lda _y0
	and #7
	sta t
	lda _x0
	and #$f8
	ora t
	tay
	lda dy
	cmp dx
	bcs steep
	ldx dx
	inx
	lda dx
	lsr
	sta err
@l:	lda mbit
	ora (p),y
	sta (p),y
	lsr mbit
	bcc :+
	ror mbit
	tya
	clc
	adc #8
	tay
:	lda err
	sec
	sbc dy
	bcs @n
	adc dx
	sta err
	bit dir
	bmi @up
	tya
	and #7
	cmp #7
	beq @dn
	iny
	dex
	bne @l
	rts
@dn:	tya
	sbc #7
	tay
	inc p+1
	dex
	bne @l
	rts
@up:	tya
	and #7
	beq @uu
	dey
	dex
	bne @l
	rts
@uu:	tya
	ora #7
	tay
	dec p+1
	dex
	bne @l
	rts
@n:	sta err
	dex
	bne @l
	rts
steep:	ldx dy
	inx
	lda dy
	lsr
	sta err
@l:	lda mbit
	ora (p),y
	sta (p),y
	bit dir
	bmi @up
	tya
	and #7
	cmp #7
	beq @dn
	iny
	bne @x
@dn:	tya
	sbc #7
	tay
	inc p+1
	bne @x
@up:	tya
	and #7
	beq @uu
	dey
	jmp @x
@uu:	tya
	ora #7
	tay
	dec p+1
@x:	lda err
	sec
	sbc dx
	bcs :+
	adc dy
	sta err
	lsr mbit
	bcc @s
	ror mbit
	tya
	clc
	adc #8
	tay
@s:	dex
	bne @l
	rts
:	sta err
	dex
	bne @l
	rts
bits:	.byte $80,$40,$20,$10,8,4,2,1

; ---- RACE: 64 bytes by 256 lines, a row of 8 lines is 512 bytes from $5200 on
; p = address of byte x0 in line y0; y = 0
place:	lda _y0
	lsr
	lsr
	and #$fe
	clc
	adc #$52
	sta p+1
	lda _x0
	asl
	asl
	asl
	bcc :+
	inc p+1
:	sta p
	lda _y0
	and #7
	ora p
	sta p
	rts
; void erase(void): the empty road again, wide bytes from x0, high lines from y0. void fill is the same with the whole width
_fill:
_erase:	lda _x0
	clc
	adc _wide
	sta _x1
	dec _x1
@line:	jsr place
	lda _y0
	sec
	sbc #56
	bcs @road
	lda #$f0		; the sky: colour 12
	bne @same
@road:	tax
	lda _r_b,x		; which of the 4 stripes
	and #3
	sta t
	; all in the grass?
	lda _x1
	cmp _r_g,x
	bcc @grass
	lda #63
	sec
	sbc _x0
	cmp _r_g,x
	bcc @grass
	; all on one half of the road?
	lda _x0
	cmp _r_c,x
	bcc @mixed
	lda _x1
	cmp #31
	bcs :+
	lda #$0c		; colour 2
	bne @same
:	lda _x0
	cmp #33
	bcc @mixed
	lda #63
	sbc _x1
	cmp _r_c,x
	bcc @mixed
	lda #$0c
	bne @same
@grass:	ldx t
	lda grass,x
@same:	sta u
	ldy #0
	ldx _wide
@s:	lda u
@s1:	sta (p),y
	tya
	clc
	adc #8
	tay
	bcs @s2
	dex
	bne @s
	beq @next
@s2:	inc p+1
	dex
	bne @s
@next:	inc _y0
	dec _high
	bne @line
	rts
@mixed:	ldy #0
	lda _x0
	sta gx
@m:	lda gx
	cmp #32
	bcc :+
	lda #63
	sbc gx
:	cmp _r_g,x
	bcc @mg
	cmp _r_c,x
	bcc @mc
	cmp #31
	beq @mc			; the middle of the road
@mr:	lda #$0c
	bne @mp
@mg:	stx dx
	ldx t
	lda grass,x
	ldx dx
	jmp @mp
@mc:	stx dx
	ldx t
	lda curb,x
	ldx dx
@mp:	sta (p),y
	tya
	clc
	adc #8
	tay
	bcc :+
	inc p+1
:	inc gx
	lda _x1
	cmp gx
	bcs @m
	jmp @next
grass:	.byte $75,$77,$7d,$7f	; colours 4 to 7, each beside a point of 15
curb:	.byte $c0,$c3,$cc,$cf	; 8 to 11

; void plot(void): a picture of wide by high bytes from src; 0 is nothing
_plot:	jsr place
	ldy #0
	sty t
	ldx _wide
	stx cnt
@l:	ldy #0
	lda (_src),y
	beq @no
	tax
	ldy t
	lda (p),y
	and _mask,x
	stx u
	ora u
	sta (p),y
@no:	inc _src
	bne :+
	inc _src+1
:	lda t
	clc
	adc #8
	sta t
	bcc :+
	inc p+1
:	dec cnt
	bne @l
	inc _y0
	dec _high
	bne _plot
	rts

; ---- CROWD: teletext. void figures(void): n figures in one lane of three lines. src: 15 signs each, vc: 40 bytes for each line
	.segment "BSS2"
_screen: .res 120
fx:	.res 12
fs:	.res 12
	.export _fx, _fs
_fx=fx
_fs=fs
	.code
	.import _shapes
_figures:
	ldx #39
	lda #$20
@c:	sta _screen,x
	sta _screen+40,x
	sta _screen+80,x
	dex
	bne @c
	stx col
@f:	ldx col
	cpx _n
	bcs @done
	lda fs,x		; shape times 15
	asl
	asl
	asl
	asl
	sec
	sbc fs,x
	tay
	lda fx,x
	tax
	lda #5
	sta cnt
@g:	cpx #39
	bcs @skip
	lda _screen+1,x
	ora _shapes,y
	sta _screen+1,x
	lda _screen+41,x
	ora _shapes+5,y
	sta _screen+41,x
	lda _screen+81,x
	ora _shapes+10,y
	sta _screen+81,x
@skip:	inx
	iny
	dec cnt
	bne @g
	inc col
	bne @f
@done:	lda _lane		; to the screen
	sta p
	lda #$7c
	sta p+1
	lda _lane
	asl
	asl
	asl
	sta p
	lda #0
	rol
	sta t
	lda p
	asl
	rol t
	asl
	rol t
	clc
	adc p
	sta p
	lda t
	adc #$7c
	sta p+1
	lda _lane		; (lane * 8 passed 256: once more)
	and #$20
	beq :+
	inc p+1
:	ldy #119
@w:	lda _screen,y
	sta (p),y
	dey
	bne @w
	lda _screen
	sta (p),y
	rts

; void wipe(void): nothing from $5200 to $7fff
_wipe:	lda #$52
	sta p+1
	lda #0
	sta p
	tay
@l:	sta (p),y
	iny
	bne @l
	inc p+1
	bpl @l
	rts

; ---- BATTLE: 32 rays, each a strip of 4 points (one byte), 160 lines from page on
	.segment "BSS5"
_depth:	.res 32
	.code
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
	lda #4
@d:	ora side
	and #7
	tax
	lda paint,x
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
; the strip: 80 - half lines of the sky, the wall, the ground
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
	asl
	asl
	asl
	sta p
	lda _page
	sta p+1
	ldx #20
	lda #0
	sta t			; line
@row:	lda t
	clc
	adc #7
	cmp dx
	bcc @sky
	lda t
	cmp dx
	bcc @mix
	cmp dy
	bcs @grd
	adc #7
	cmp dy
	bcs @mix
	lda side
	ldy #7
@b8:	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	dey
	sta (p),y
	jmp @nx
@sky:	lda #0
	ldy #7
	bne @b8
@grd:	ldy #7
@g:	lda soil,y
	sta (p),y
	dey
	bpl @g
	bmi @nx
@mix:	ldy #0
@mx:	tya
	clc
	adc t
	cmp dx
	bcc @ms
	cmp dy
	bcs @mg
	lda side
	bcc @mp
@ms:	lda #0
	beq @mp
@mg:	lda soil,y
@mp:	sta (p),y
	iny
	cpy #8
	bne @mx
@nx:	lda t
	clc
	adc #8
	sta t
	inc p+1
	dex
	bne @row
	inc col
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
	.zeropage
t2x:	.res 1
t2y:	.res 1
	.code
paint:	.byte $0f,$0f,$5f,$af,$f0,$f0,$f5,$fa
soil:	.byte $88,0,$22,0,$88,0,$22,0

; void thing(void): one strip of a picture of 16 signs (src) at strip x0, from line y0 on, high lines, as high as wide says
_thing:	lda _x0
	asl
	asl
	asl
	sta p
	lda #0
	sta err
	sta u
@l:	lda _y0
	cmp #160
	bcs @no
	lsr
	lsr
	lsr
	clc
	adc _page
	sta p+1
	ldy u
	lda (_src),y
	beq @no
	cmp #1
	bne :+
	lda #0
:	tax
	lda _y0
	and #7
	tay
	txa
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
