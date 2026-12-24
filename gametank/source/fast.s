; the chips of the GameTank: start, picture interrupt, sound processor, blitter, and the loops that must be fast
	.setcpu "65C02"
	.exportzp _ticks,_pend,_dma,_bank,_beat,_bx,_by,_bw,_bh,_bc,_rq,_mx,_rbend,_rdep,_rside,_dx,_dy,_rx,_ry,_src,_dst
	.export _wb,_fill,_spr,_quad,_flip,_land,_landgen,_road,_ray,_walls,_row32,_bars,_rh,_rt,_mid,_sound,_quiet,__STARTUP__:absolute=1
	.import _main,_maze,_itx,_ity,_itw,_ith,_landz,_lands,_landsh,_roadz,_roadw,_roade,_wpage,_wx,_wyy,_tunel,_tuneh,_bassl,_bassh
	.import __ACP_LOAD__,__ACP_SIZE__,__DATA_LOAD__
	.importzp sp
	.export _snd_rst
BANK=$2005
DMA=$2007
VX=$4000
VY=$4001
GX=$4002
GY=$4003
WD=$4004
HT=$4005
GO=$4006
COL=$4007
SND=$3000
	.segment "ZEROPAGE"
_ticks:	.res 2
_pend:	.res 1
_dma:	.res 1
_bank:	.res 1
_beat:	.res 1
busy:	.res 1
_bx:	.res 1
_by:	.res 1
_bw:	.res 1
_bh:	.res 1
_bc:	.res 1
_rq:	.res 1
_mx:	.res 1
_rbend:	.res 2
_rdep:	.res 1
_rside:	.res 1
_dx:	.res 2
_dy:	.res 2
_rx:	.res 2
_ry:	.res 2
_src:	.res 2
_dst:	.res 2
xd:	.res 2
xx:	.res 2
t0:	.res 1
t1:	.res 1
t2:	.res 1
	.segment "BSS"
_rh:	.res 64
_rt:	.res 64
_mid:	.res 60
	.segment "CODE"
start:	sei
	cld
	ldx #$FF
	txs
	stz $2006		; sound processor stands still
	stz BANK
	inx
	txa
:	sta 0,x
	inx
	bne :-
	ldy #2			; memory from 0200 to 1FFF
	sty 1
@1:	sta (0),y
	iny
	bne @1
	inc 1
	ldx 1
	cpx #$20
	bne @1
	stz 0
	stz 1
	stz $200
	stz $201
	stz sp
	lda #$20
	sta sp+1
	lda #$38
	sta _bank		; the sides cut off
	sta BANK
	lda #1|4|16|64
	sta _dma
	sta DMA
	stz GO
	cli
	jsr _main
:	bra :-
; the picture has ended
nmi:	pha
	inc _ticks
	bne :+
	inc _ticks+1
:	lda _pend
	beq @1
	stz _pend
	lda _dma		; show the new picture, draw into the other
	eor #2
	sta _dma
	sta DMA
	lda _bank
	eor #8
	sta _bank
	sta BANK
@1:	lda _beat
	beq @9
	phx
	jsr music
	plx
@9:	pla
	rti
irq:	stz GO			; the blitter is ready
	stz busy
	rti
music:	lda _ticks
	and #7
	bne @1
	lda _ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda _tunel,x
	sta SND+f0
	lda _tuneh,x
	sta SND+f0+1
	lda #40
	sta SND+v0
	txa
	lsr
	bcs @2
	lsr
	tax
	lda _bassl,x
	sta SND+f1
	lda _bassh,x
	sta SND+f1+1
	lda #44
	sta SND+v1
	rts
@2:	lda #24
	sta SND+v2
	rts
@1:	lda SND+v0
	beq :+
	dec SND+v0
	dec SND+v0
:	lda SND+v1
	beq :+
	dec SND+v1
	dec SND+v1
:	lda SND+v2
	beq :+
	sec
	sbc #6
	sta SND+v2
:	rts
_quiet:	stz _beat
	stz SND+v0
	stz SND+v1
	stz SND+v2
	rts
; the sound processor gets its program and starts
_sound:	stz $2006
	ldx #0
:	lda __ACP_LOAD__,x
	sta SND+$200,x
	inx
	bne :-
:	stz SND,x
	inx
	bne :-
	lda #<acstart
	sta SND+$FFC
	lda #>acstart
	sta SND+$FFD
	lda #<acirq
	sta SND+$FFE
	lda #>acirq
	sta SND+$FFF
	lda #<acnmi
	sta SND+$FFA
	lda #>acnmi
	sta SND+$FFB
_snd_rst:
	stz $2000
	lda #$FF
	sta $2006
	rts
	.segment "ACP"
f0=0
f1=2
p0=4
p1=6
v0=8
v1=9
v2=10
ns=12
ac=14
acstart:
	sei
	ldx #$FF
	txs
	lda #1
	sta ns
	cli
:	wai
	bra :-
acnmi:	rti
acirq:	clc
	lda p0
	adc f0
	sta p0
	lda p0+1
	adc f0+1
	sta p0+1
	clc
	lda p1
	adc f1
	sta p1
	lda p1+1
	adc f1+1
	sta p1+1
	lda #128
	bit p0+1
	bmi :+
	sec
	sbc v0
	bra @1
:	clc
	adc v0
@1:	bit p1+1
	bmi :+
	sec
	sbc v1
	bra @2
:	clc
	adc v1
@2:	sta ac
	lsr ns+1
	ror ns
	bcc @3
	lda ns+1
	eor #$B4
	sta ns+1
	lda ac
	clc
	adc v2
	sta $8000
	rti
@3:	lda ac
	sta $8000
	rti
	.segment "CODE"
_wb:
:	lda busy
	bne :-
	rts
.macro ready
	lda busy
	bne *-2
.endmacro
.macro go
	lda #1
	sta busy
	sta GO
.endmacro
; a rectangle of one colour: bx by bw bh, bc is the colour turned over
_fill:	ready
	lda _dma
	ora #8
	sta DMA
	lda _bx
	sta VX
	lda _by
	sta VY
	lda _bw
	sta WD
	lda _bh
	sta HT
	lda _bc
	sta COL
	go
	rts
; the full width of 128 is more than one rectangle can be
_bars:	ready
	lda _dma
	ora #8
	sta DMA
	stz VX
	lda _by
	sta VY
	lda #127
	sta WD
	lda _bh
	sta HT
	lda _bc
	sta COL
	go
	ready
	lda #127
	sta VX
	lda _by
	sta VY
	lda #1
	sta WD
	lda _bh
	sta HT
	go
	rts
; picture a of sprite page 0 at bx, by
_spr:	tax
	ready
	lda _dma
	sta DMA
	lda _bank
	sta BANK
	lda _bx
	sta VX
	lda _by
	sta VY
	lda _itx,x
	sta GX
	lda _ity,x
	sta GY
	lda _itw,x
	sta WD
	lda _ith,x
	sta HT
	go
	rts
; opens quarter a of the sprite page that is in bank for the processor
_quad:	tax
	ready
	lda _bank
	sta BANK
	lda _dma
	sta DMA
	lda #$F0
	sta VX
	sta VY
	txa
	lsr
	ror
	sta GX
	txa
	lsr
	lsr
	ror
	sta GY
	lda #1
	sta WD
	sta HT
	go
	ready
	lda _dma
	and #255-1
	sta DMA
	rts
_flip:	ready
	lda #1
	sta _pend
:	lda _pend
	bne :-
	rts
; the land: 58 lines from 70, each from one of two pictures on sprite page 1
_land:	ready
	lda _dma
	ora #128
	sta DMA
	lda _bank
	ora #1
	sta BANK
	ldx #57
@1:	lda _landz,x
	clc
	adc _rq
	and #16
	asl
	asl
	asl
	sta t0			; 128: the second picture
	txa
	clc
	adc t0
	tay
	ready
	stz VX
	stz GX
	sty GY
	txa
	clc
	adc #70
	sta VY
	lda #127
	sta WD
	lda #1
	sta HT
	sta busy
	sta GO
	ready
	lda #127
	sta VX
	sta GX
	lda #1
	sta WD
	sta busy
	sta GO
	dex
	bpl @1
	ready
	lda _bank
	sta BANK
	rts
; one line of the land, a: number, colours in bc and bc+1 (rq), to dst
_landgen:
	tax
	lda _lands,x
	sta t0
	lda _landsh,x
	sta t1
	; right half counts up from the middle, left half is its mirror with the other colour
	stz xd
	stz xd+1
	ldx #0
@1:	clc
	lda xd
	adc t0
	sta xd
	lda xd+1
	adc t1
	sta xd+1
	lsr
	bcs @2
	lda _bc
	ldy _rq
	bra @3
@2:	lda _rq
	ldy _bc
@3:	sty t2
	pha
	txa
	ora #64
	tay
	pla
	sta (_dst),y
	txa
	eor #63
	tay
	lda t2
	sta (_dst),y
	inx
	cpx #64
	bne @1
	rts
_row32:	ldy #31
:	lda (_src),y
	sta (_dst),y
	dey
	bpl :-
	rts
; the road: 60 lines from 68, from below: grass, edge, road, middle
_road:	stz xd
	stz xd+1
	stz xx
	lda #63
	sta xx+1
	ldx #59
@1:	ldy #0
	clc
	lda xx
	adc xd
	sta xx
	lda xx+1
	adc xd+1
	sta xx+1
	sta _mid,x
	clc
	lda xd
	adc _rbend
	sta xd
	lda xd+1
	adc _rbend+1
	sta xd+1
	lda _roadz,x
	clc
	adc _rq
	sta t0
	and #16
	beq :+
	ldy #1
:	ready
	lda _dma
	ora #8
	sta DMA
	stz VX
	txa
	clc
	adc #68
	sta _by
	sta VY
	lda #127
	sta WD
	lda #1
	sta HT
	lda grass,y
	sta COL
	go
	lda _roade,x		; edge: road and its width on both sides
	clc
	adc _roadw,x
	sta t1
	asl
	sta t2
	lda _mid,x
	sec
	sbc t1
	ready
	lda _mid,x
	sec
	sbc t1
	sta VX
	lda _by
	sta VY
	lda t2
	cmp #127
	bcc :+
	lda #127
:	sta WD
	lda t0
	and #8
	lsr
	lsr
	lsr
	tay
	lda edge,y
	sta COL
	go
	lda _mid,x
	sec
	sbc _roadw,x
	sta t1
	lda _roadw,x
	asl
	sta t2
	ready
	lda t1
	sta VX
	lda _by
	sta VY
	lda t2
	sta WD
	lda road,y
	sta COL
	go
	cpy #0
	beq @5
	lda _roade,x
	lsr
	sta t1
	lda _mid,x
	sec
	sbc t1
	sta t1
	ready
	lda t1
	sta VX
	lda _by
	sta VY
	lda _roade,x
	sta WD
	lda #<~$07
	sta COL
	go
@5:	ready
	lda #127
	sta VX
	lda _by
	sta VY
	lda #1
	sta WD
	lda t0
	and #16
	beq :+
	lda #1
:	tay
	lda grass,y
	sta COL
	go
	dex
	bmi :+
	jmp @1
:	rts
grass:	.byte <~$FB,<~$FA
edge:	.byte <~$07,<~$5B
road:	.byte <~$02,<~$03
; a ray: steps of an eighth of a field until a wall
_ray:	stz _rdep
	stz _rside
@1:	inc _rdep
	clc
	lda _rx
	adc _dx
	sta _rx
	lda _rx+1
	adc _dx+1
	sta _rx+1
	lda _ry+1
	asl
	asl
	asl
	asl
	ora _rx+1
	tay
	lda _maze,y
	bne @2
	clc
	lda _ry
	adc _dy
	sta _ry
	lda _ry+1
	adc _dy+1
	sta _ry+1
	asl
	asl
	asl
	asl
	ora _rx+1
	tay
	lda _maze,y
	beq @1
	inc _rside
@2:	cmp #1
	beq @3
	inc _rside
	inc _rside
@3:	rts
; 64 columns of wall, two points wide: rh half the height, rt the sort (two high bits) and the place on the stones (0 to 15)
_walls:	ldx #63
@1:	lda _rt,x
	lsr
	lsr
	lsr
	lsr
	lsr
	lsr
	tay
	lda _rh,x
	clc
	adc sort48,y
	dec
	tay
	ready
	lda _dma
	ora #128
	sta DMA
	lda _bank
	ora _wpage,y
	sta BANK
	lda _rt,x
	and #15
	asl
	clc
	adc _wx,y
	sta GX
	lda _wyy,y
	sta GY
	txa
	asl
	sta VX
	lda #66
	sec
	sbc _rh,x
	sta VY
	lda #2
	sta WD
	lda _rh,x
	asl
	sta HT
	go
	dex
	bpl @1
	ready
	lda _bank
	sta BANK
	rts
sort48:	.byte 0,48,96,144
	.segment "VEC"
	.word nmi,start,irq
