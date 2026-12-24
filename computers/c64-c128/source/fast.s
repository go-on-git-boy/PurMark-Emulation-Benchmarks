; fast.s : start of the program, interrupts, and the parts that have to be quick. For the Commodore 64 and, with -D C128=1, for the Commodore 128 in its own mode
	.export _tick, _wait, _smul, _umul, _line, _clear, _rays, _hush, _shift, _rows, _coarse, _copy, _same, _put, _rnd, _rs, _hills_race, _crowd_rows
	.exportzp _cx, _x0, _y0, _x1, _y1, _page, _ras, _src, _dst, _vc, _px, _pz, _yaw, _song, _curve, _pos, _len, _zp, _zon, _zx, _pi, _pxx, _pyy, _pss, _pcc, _off, _far_off
	.export _place, _depth, _list_a, _list_b, _sq_l, _sq_h, __STARTUP__ : absolute = 1
	.import _main, _sine, _tune_l, _tune_h, _bass_l, _bass_h, _maze, _ray_lo, _ray_hi, _near, _far, _fish, _race_z, _race_road, _race_hill, _crowd_map, _crowd_hill
	.import __EXTRA_LOAD__, __EXTRA_RUN__, __EXTRA_SIZE__
	.import __LOW_LOAD__, __LOW_RUN__, __LOW_SIZE__
	.import __HIGH_LOAD__, __HIGH_RUN__, __HIGH_SIZE__
	.importzp sp
_sq_l=$9000
_sq_h=$9200
T16=$9400			; for each line of the road: shift, grass, lines; and the same a second time at $9700
	.zeropage
_tick:	.res 2
_ras:	.res 2			; the list for the way down the screen: line, number of writes, then address and value for each; 0 at the end
rasp:	.res 2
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
_dst:	.res 2
_vc:	.res 1
_px:	.res 2
_pz:	.res 2
_yaw:	.res 2
_curve:	.res 2
goal:	.res 1
_pos:	.res 1
_len:	.res 2
_zp:	.res 2
_zon:	.res 1
_zx:	.res 1
_pi:	.res 1
_pxx:	.res 2
_pyy:	.res 1
_pss:	.res 1
_pcc:	.res 1
_off:	.res 1
_far_off: .res 1
lm:	.res 1
errs:	.res 1
dym:	.res 1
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

	.segment "BASIC"
	.ifdef C128
	.word $1c01
	.org $1c01
	.else
	.word $0801
	.org $0801
	.endif
	.word nextl
	.word 10
	.byte $9e,"7296",0	; SYS 7296 = $1c80
nextl:	.word 0
	.reloc

	.segment "STARTUP"
	sei
	cld
	.ifdef C128
	lda #$3e		; memory everywhere, but the chips from $d000 on
	sta $ff00
	.else
	lda #$2f
	sta 0
	lda #$35
	sta 1
	.endif
	ldx #$ff
	txs
	lda #$7f
	sta $dc0d
	sta $dd0d
	lda $dc0d
	lda $dd0d
	lda #$0b
	sta $d011
	lda #<__LOW_LOAD__	; a part of the program to $0400
	sta p
	lda #>__LOW_LOAD__
	sta p+1
	lda #<__LOW_RUN__
	sta q
	lda #>__LOW_RUN__
	sta q+1
	ldx #>(__LOW_SIZE__+255)
	jsr pages
	lda #<__HIGH_LOAD__	; tables to $e000
	sta p
	lda #>__HIGH_LOAD__
	sta p+1
	lda #<__HIGH_RUN__
	sta q
	lda #>__HIGH_RUN__
	sta q+1
	ldx #>(__HIGH_SIZE__+255)
	jsr pages
	lda #<__EXTRA_LOAD__	; another part of the program to $c800
	sta p
	lda #>__EXTRA_LOAD__
	sta p+1
	lda #<__EXTRA_RUN__
	sta q
	lda #>__EXTRA_RUN__
	sta q+1
	ldx #>(__EXTRA_SIZE__+255)
	jsr pages
	lda #0			; sprites also to the other bank
	sta p
	sta q
	lda #$50
	sta p+1
	lda #$80
	sta q+1
	ldx #$0c
	jsr pages
	lda #$c0		; nothing in $c000 to $c7ff
	sta p+1
	ldx #$08
	lda #0
	tay
@z:	sta (p),y
	iny
	bne @z
	inc p+1
	dex
	bne @z
	ldx #0			; squares / 4: from x to x + 1 it is (x + 1) / 2 more
	stx p
	stx p+1
@q1:	lda p
	sta _sq_l,x
	lda p+1
	sta _sq_h,x
	txa
	clc
	adc #1
	ror
	jsr @more
	bne @q1
@q2:	lda p
	sta _sq_l+256,x
	lda p+1
	sta _sq_h+256,x
	txa
	clc
	adc #1
	ror
	ora #$80
	jsr @more
	bne @q2
	ldx #2			; and nothing in the zero page
	lda #0
@zz:	sta 0,x
	inx
	bne @zz
	lda #<irq
	sta $fffe
	lda #>irq
	sta $ffff
	lda #<nmi
	sta $fffa
	lda #>nmi
	sta $fffb
	lda #<nothing
	sta _ras
	sta rasp
	lda #>nothing
	sta _ras+1
	sta rasp+1
	lda #250
	sta $d012
	lda #1
	sta $d01a
	sta $d019
	lda #0
	sta _tick
	sta _tick+1
	sta _song
	sta sp
	lda #$d0
	sta sp+1
	cli
	jmp _main
@more:	clc
	adc p
	sta p
	bcc :+
	inc p+1
:	inx
	rts
pages:	ldy #0
@l:	lda (p),y
	sta (q),y
	iny
	bne @l
	inc p+1
	inc q+1
	dex
	bne @l
	rts

	.rodata
nothing: .byte 0

	.code
; ---- 50 times a second at line 250, and at the lines in the list
irq:	pha
	txa
	pha
	tya
	pha
again:	lda #1
	sta $d019
	ldy #0
	lda (rasp),y
	bne :+
	jmp vsync
:	iny
	lda (rasp),y
	bpl @few
	cmp #$ff
	beq road
	jmp zone
@few:	tax
@w:	iny
	lda (rasp),y
	sta @a+1
	iny
	lda (rasp),y
	sta @a+2
	iny
	lda (rasp),y
@a:	sta $ffff
	dex
	bne @w
next:	tya
	sec
	adc rasp
	sta rasp
	bcc :+
	inc rasp+1
:	ldy #0
	lda (rasp),y
	bne :+
	lda #250
:	sta $d012
	sta goal
	lda #1
	sta $d019
	lda goal
	sbc #1			; (carry clear or not, 1 or 2 lines)
	cmp $d012
	bcs out
@near:	lda $d012		; so near that it is better to wait here
	cmp goal
	bcc @near
	bcs again
out:	pla
	tay
	pla
	tax
	pla
nmi:	rti
; the road: three colours or shifts for every line, from here to line 226. The byte after the count is the page of the tables
road:	iny
	lda (rasp),y
	sta @a+2
	clc
	adc #1
	sta @b+2
	adc #1
	sta @c+2
	tya
	pha
	ldx $d012
@l:	
@a:	lda $9400,x
	pha
@b:	lda $9500,x
	tay
	pla
@w:	cpx $d012
	beq @w
	sta $d016
	sty $d021
@c:	lda $9600,x
	sta $d023
	ldx $d012
	cpx #226
	bcc @l
	pla
	tay
	jmp next
; the 8 sprites at once: page of the screen, what they share, then line, place, number and colour of each
zone:	iny
	lda (rasp),y
	sta @p0+2
	sta @p1+2
	sta @p2+2
	sta @p3+2
	sta @p4+2
	sta @p5+2
	sta @p6+2
	sta @p7+2
	iny
	lda (rasp),y
	sta $d015
	iny
	lda (rasp),y
	sta $d010
	iny
	lda (rasp),y
	sta $d01c
	iny
	lda (rasp),y
	sta $d01d
	iny
	lda (rasp),y
	sta $d017
	iny
	lda (rasp),y
	sta $d01b
	iny
	lda (rasp),y
	sta $d001
	iny
	lda (rasp),y
	sta $d000
	iny
	lda (rasp),y
@p0:	sta $5ff8+0
	iny
	lda (rasp),y
	sta $d027
	iny
	lda (rasp),y
	sta $d003
	iny
	lda (rasp),y
	sta $d002
	iny
	lda (rasp),y
@p1:	sta $5ff8+1
	iny
	lda (rasp),y
	sta $d028
	iny
	lda (rasp),y
	sta $d005
	iny
	lda (rasp),y
	sta $d004
	iny
	lda (rasp),y
@p2:	sta $5ff8+2
	iny
	lda (rasp),y
	sta $d029
	iny
	lda (rasp),y
	sta $d007
	iny
	lda (rasp),y
	sta $d006
	iny
	lda (rasp),y
@p3:	sta $5ff8+3
	iny
	lda (rasp),y
	sta $d02a
	iny
	lda (rasp),y
	sta $d009
	iny
	lda (rasp),y
	sta $d008
	iny
	lda (rasp),y
@p4:	sta $5ff8+4
	iny
	lda (rasp),y
	sta $d02b
	iny
	lda (rasp),y
	sta $d00b
	iny
	lda (rasp),y
	sta $d00a
	iny
	lda (rasp),y
@p5:	sta $5ff8+5
	iny
	lda (rasp),y
	sta $d02c
	iny
	lda (rasp),y
	sta $d00d
	iny
	lda (rasp),y
	sta $d00c
	iny
	lda (rasp),y
@p6:	sta $5ff8+6
	iny
	lda (rasp),y
	sta $d02d
	iny
	lda (rasp),y
	sta $d00f
	iny
	lda (rasp),y
	sta $d00e
	iny
	lda (rasp),y
@p7:	sta $5ff8+7
	iny
	lda (rasp),y
	sta $d02e
	jmp next
vsync:	inc _tick
	bne :+
	inc _tick+1
:	lda _ras
	sta rasp
	lda _ras+1
	sta rasp+1
	.ifdef C128
	lda #1			; below the picture the processor goes at 2 MHz
	sta $d030
	.endif
	ldy #0
	lda (rasp),y
	bne :+
	lda #250
:	sta $d012
	lda #1
	sta $d019
	lda _song
	beq :+
	jsr music
:	jmp out

	.segment "LOW"
; ---- the SID: the lead with a pulse that gets wider and narrower, the same later on a saw, bass and drums, all through the filter
_hush:	sei
	ldx #24
	lda #0
	sta _song
	sta beat
@l:	sta $d400,x
	dex
	bpl @l
	cli
	rts
music:	lda beat
	bne @soft
	inc note
	lda note
	and #31
	tax
	lda _tune_l,x
	sta $d400
	lda _tune_h,x
	sta $d401
	lda note
	sec
	sbc #3
	and #31
	tax
	lda _tune_l,x
	sta $d407
	lda _tune_h,x
	sta $d408
	lda #$09
	sta $d405
	sta $d40c
	lda #$88
	sta $d406
	lda #$68
	sta $d40d
	lda #$0a
	sta $d413
	lda #$a9
	sta $d414
	lda #$41
	sta $d404
	lda #$21
	sta $d40b
	lda note
	and #3
	cmp #2
	beq @drum
	lda note
	lsr
	lsr
	and #7
	tax
	lda _bass_l,x
	sta $d40e
	lda _bass_h,x
	sta $d40f
	lda #$21
	sta $d412
	bne @soft
@drum:	lda #$28
	sta $d40f
	lda #$81
	sta $d412
@soft:	lda _tick
	asl
	sta $d402
	lda _tick
	lsr
	lsr
	lsr
	and #7
	ora #4
	sta $d403
	ldx _tick
	lda _sine,x
	lsr
	eor #$40
	clc
	adc #$20
	sta $d416
	lda #$a7
	sta $d417
	lda #$1f
	sta $d418
	inc beat
	lda beat
	cmp #4
	bne :+
	lda #$40		; let go
	sta $d404
	lda #$20
	sta $d40b
	lda note
	and #3
	cmp #2
	bne @r
	lda #$80
	sta $d412
	rts
:	cmp #6
	bcc @r
	lda #0
	sta beat
@r:	rts

	.code
; void wait(void): until the next line 250
_wait:	lda _tick
@w:	cmp _tick
	beq @w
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

; ---- void line(void): from x0,y0 to x1,y1 in a picture 256 wide, 160 high, that begins one row down and 32 to the right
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
	tax
	lda row_l,x
	sta p
	lda row_h,x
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
	bcc :+
	jmp steep
:	lda dy
	beq @level
	jmp flat
@level:	ldx dx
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
	lda p
	clc
	adc #$40
	sta p
	lda p+1
	adc #1
	sta p+1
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
	lda p
	sec
	sbc #$40
	sta p
	lda p+1
	sbc #1
	sta p+1
	dex
	bne @l
	rts
@n:	sta err
	dex
	bne @l
	rts
; more wide than high: points of one line in one byte go in together. a: err, lm: from the first of them to the right
flat:	ldx dy
	dex
	stx dym
	ldx _x0
	txa
	and #7
	tax
	lda right,x
	sta lm
	ldx dx
	inx
	lda dx
	lsr
	clc
@l:	dex
	beq @last
	sbc dym
	bcc @step
	lsr mbit
	bcc @l
	sta errs
	lda lm
	ora (p),y
	sta (p),y
	lda #$ff
	sta lm
	lda #$80
	sta mbit
	tya
	clc
	adc #8
	tay
	clc
	lda errs
	jmp @l
@last:	ldx mbit
	dex
	txa
	eor #$ff
	and lm
	ora (p),y
	sta (p),y
	rts
@step:	adc dx
	sta errs
	lda mbit
	sec
	sbc #1
	sta t
	eor #$ff
	and lm
	ora (p),y
	sta (p),y
	lsr mbit
	bcc :+
	lda #$80
	sta mbit
	tya
	clc
	adc #8
	tay
	lda #$ff
	bne @s
:	lda t
@s:	sta lm
	tya
	and #7
	bit dir
	bmi @up
	cmp #7
	beq @dn
	iny
@go:	clc
	lda errs
	jmp @l
@dn:	tya
	sbc #7
	tay
	lda p
	clc
	adc #$40
	sta p
	lda p+1
	adc #1
	sta p+1
	jmp @go
@up:	beq @uu
	dey
	jmp @go
@uu:	tya
	ora #7
	tay
	lda p
	sec
	sbc #$40
	sta p
	lda p+1
	sbc #1
	sta p+1
	jmp @go
right:	.byte $ff,$7f,$3f,$1f,$0f,7,3,1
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
	lda p
	clc
	adc #$40
	sta p
	lda p+1
	adc #1
	sta p+1
	bne @x
@up:	tya
	and #7
	beq @uu
	dey
	jmp @x
@uu:	tya
	ora #7
	tay
	lda p
	sec
	sbc #$40
	sta p
	lda p+1
	sbc #1
	sta p+1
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


; ---- void copy(void): len bytes from src to dst
_copy:	ldy #0
	ldx _len+1
	beq @r
@l:	lda (_src),y
	sta (_dst),y
	iny
	bne @l
	inc _src+1
	inc _dst+1
	dex
	bne @l
@r:	cpy _len
	beq @e
	lda (_src),y
	sta (_dst),y
	iny
	bne @r
@e:	rts

; ---- void same(v): len bytes from dst on are all v
_same:	sta t
	ldy #0
	ldx _len+1
	beq @r
@l:	sta (_dst),y
	iny
	bne @l
	inc _dst+1
	dex
	bne @l
@r:	cpy _len
	beq @e
	lda t
	sta (_dst),y
	iny
	bne @r
@e:	rts

; ---- void clear(page): 20 rows, 256 of 320, for FLIGHT
	.segment "LOW"
_clear:	cmp #$a0
	beq @b
	lda #0
	tax
@la:
	.repeat 20,i
	sta $6160+i*320,x
	.endrep
	inx
	beq @r
	jmp @la
@b:	lda #0
	tax
@lb:
	.repeat 20,i
	sta $a160+i*320,x
	.endrep
	inx
	beq @r
	jmp @lb
@r:	rts

	.code
; ---- RACE. void shift(page): the three tables for the lines 130 to 226 at that page, from curve and pos; then where each row begins (coarse)
_shift:	sta @a+2
	sta @a2+2
	clc
	adc #1
	sta @g+2
	adc #1
	sta @m+2
	lda #0			; from the bottom up: slope += curve, _place += slope
	sta wx
	sta wx+1
	sta wy
	lda #128
	sta wy+1
	ldy #95
@row:	tya			; the last line of a row: where does the row begin?
	and #7
	cmp #7
	bne @in
@in:	lda wx
	clc
	adc _curve
	sta wx
	lda wx+1
	adc _curve+1
	sta wx+1
	ldx #0			; place += slope / 16384
	stx u
	asl
	bcc :+
	dec u
:	asl
	rol u
	clc
	adc wy
	sta wy
	lda wy+1
	adc u
	sta wy+1
	sta _place,y
	dey
	bpl @in
	ldx #11			; each row: the smaller one of both ends
@r:	txa
	asl
	asl
	asl
	tay
	lda _place,y
	cmp _place+7,y
	bcc :+
	lda _place+7,y
:	and #$f8
	sta t
	lsr
	lsr
	lsr
	sta _coarse,x
	lda #8
	sta cnt
@f:	lda _place,y
	sec
	sbc t
	cmp #8
	bcc :+
	lda #7
:	ora #$10
@a:	sta $9400+130,y
	lda _race_z,y
	clc
	adc _pos
	and #$10
	beq :+
	lda #8
:	eor #13			; light green or green
@g:	sta $9500+130,y
	lda _race_z,y
	clc
	adc _pos
	and #$08
	beq :+
	lda #1
:	eor #1
	bne :+
	lda #2
:
@m:	sta $9600+130,y
	iny
	dec cnt
	bne @f
	dex
	bpl @r
	lda #$10
@a2:	sta $9400+226
	rts
; void rows(void): the 12 rows of the road to the screen at $5c00, from row 10 on
_rows:	ldx #11
@r:	lda road_l,x
	sec
	sbc _coarse,x
	sta @a+1
	lda road_h,x
	sbc #0
	sta @a+2
	lda scr_l,x
	sta @b+1
	lda scr_h,x
	sta @b+2
	ldy #39
@a:	lda $ffff,y
@b:	sta $ffff,y
	dey
	bpl @a
	dex
	bpl @r
	rts
	.rodata
road_l:	.repeat 12,i
	.byte <(_race_road+32+i*72)
	.endrep
road_h:	.repeat 12,i
	.byte >(_race_road+32+i*72)
	.endrep
scr_l:	.repeat 12,i
	.byte <($5c00+400+i*40)
	.endrep
scr_h:	.repeat 12,i
	.byte >($5c00+400+i*40)
	.endrep
row_l:	.repeat 20,i
	.byte <($160+i*320)
	.endrep
row_h:	.repeat 20,i
	.byte >($160+i*320)
	.endrep
	.bss
_place:	.res 96
_coarse: .res 12
_list_a: .res 400
_list_b: .res 400
_depth:	.res 32
	.code

; u8 rnd(void): rs = rs * 5 + 0x3DB5
_rnd:	lda _rs
	sta t
	ldx _rs+1
	stx u
	asl t
	rol u
	asl t
	rol u
	clc
	adc t
	sta _rs
	txa
	adc u
	sta _rs+1
	lda _rs
	clc
	adc #$b5
	sta _rs
	lda _rs+1
	adc #$3d
	sta _rs+1
	ldx #0
	rts
	.bss
_rs:	.res 2
	.code
; void put(void): sprite pi of the zone at zp
_put:	lda _pi
	tax
	asl
	asl
	clc
	adc #6
	tay
	lda _pyy
	sta (_zp),y
	iny
	lda _pxx
	sta (_zp),y
	iny
	lda _pss
	sta (_zp),y
	iny
	lda _pcc
	sta (_zp),y
	lda bit8,x
	ora _zon
	sta _zon
	lda _pxx+1
	beq :+
	lda bit8,x
	ora _zx
	sta _zx
:	rts
bit8:	.byte 1,2,4,8,16,32,64,128
; void hills_race(void): 7 rows of hills from off on
_hills_race:
	lda _off
	clc
	adc #39
	tax
	ldy #39
@l:
	.repeat 7,i
	lda _race_hill+i*72,x
	sta $5c00+(3+i)*40,y
	.endrep
	dex
	dey
	bpl @l
	rts
; void crowd_rows(page): 13 rows of the ground from off on, 6 of the hills from far_off on
_crowd_rows:
	cmp #$70
	bne :+
	jmp two
:
	.macro both screen
	.local g_,h_
	lda _off
	clc
	adc #39
	tax
	ldy #39
g_:
	.repeat 13,i
	lda _crowd_map+i*104,x
	sta screen+(9+i)*40,y
	.endrep
	dex
	dey
	bpl g_
	lda _far_off
	clc
	adc #39
	tax
	ldy #39
h_:
	.repeat 6,i
	lda _crowd_hill+i*104,x
	sta screen+(3+i)*40,y
	.endrep
	dex
	dey
	bpl h_
	rts
	.endmacro
	both $5c00
two:	both $7000

; ---- BATTLE: 32 rays, each a strip of 4 points (one byte wide), 160 lines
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
	tax
	lda #160
	sec
	sbc dx
	sta dy			; first line of the ground
	ldy #0
	lda #$55
	jsr fill
	ldy dx
	ldx dy
	lda side
	jsr fill
	ldy dy
	ldx #160
	lda #$55
	jsr fill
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
paint:	.byte $aa,$aa,$ee,$ba,$ff,$ff,$bb,$fe
; lines y to x - 1 of strip col with a: 160 stores one after the other, entered at y, with a return at x
fill:	sta u
	stx t2x
	cpy t2x
	bcs @r
	lda _page
	cmp #$a0
	beq @b
	lda st3_l,x
	sta @e1+1
	sta @e2+1
	lda st3_h,x
	sta @e1+2
	sta @e2+2
	lda st3_l,y
	sta @c+1
	lda st3_h,y
	sta @c+2
	bne @g
@b:	lda st3_l,x
	clc
	adc #<486
	sta @e1+1
	sta @e2+1
	lda st3_h,x
	adc #>486
	sta @e1+2
	sta @e2+2
	lda st3_l,y
	clc
	adc #<486
	sta @c+1
	lda st3_h,y
	adc #>486
	sta @c+2
@g:	lda #$60
@e1:	sta $ffff
	lda col
	asl
	asl
	asl
	tax
	lda u
@c:	jsr $ffff
	lda #$9d
@e2:	sta $ffff
@r:	rts
STORES=$9a00
	.export _stores
; the stores for both pictures (486 bytes each, the last one is never reached)
_stores: lda #<STORES
	sta p
	lda #>STORES
	sta p+1
	lda #$61
	sta u
@pic:	ldx #0
	lda u
	sta q+1
	lda #$60
	sta q
@l:	ldy #0
	lda #$9d
	sta (p),y
	iny
	lda q
	sta (p),y
	iny
	lda q+1
	sta (p),y
	lda p
	clc
	adc #3
	sta p
	bcc :+
	inc p+1
:	inc q
	inx
	txa
	and #7
	bne :+
	lda q
	clc
	adc #<312
	sta q
	lda q+1
	adc #>312
	sta q+1
:	cpx #162
	bne @l
	lda u
	eor #$c0
	sta u
	cmp #$a1
	beq @pic
	rts
	.rodata
st3_l:	.repeat 161,i
	.byte <(STORES+i*3)
	.endrep
st3_h:	.repeat 161,i
	.byte >(STORES+i*3)
	.endrep
	.code

