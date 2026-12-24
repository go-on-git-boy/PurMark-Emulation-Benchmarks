; start, the interrupts of the picture and the fast building of object lists
	.setcpu "6502"
	.exportzp _ticks,_sx,_sy,_sl,_sh,_sw,_zn,_rq,_rdep,_rside,_wrow,_beat,_bn,_base,_rbend,_dx,_dy,_rx,_ry
	.export _first,_zend,_rh,_rt,_mid,_bgs,_wait,_wipe,_landlist,_roadlist,_ray,_wallrow,_sprite,_slice,_begin_strips,_end_strips,_quiet,__STARTUP__:absolute=1
	.import _main,_maze,_landz,_roadz,_roadlo,_roadhi,_roadwb,_landdlo,_landdhi,_tunef,_tunec,_bassf
	.importzp sp
	.import _stride
BACK=$20
WSYNC=$24
CHARB=$34
CTRL=$3C
DLL=$1800
DLS=$1980
PICS=$C0
	.segment "ZEROPAGE"
_ticks:	.res 2
_sx:	.res 1
_sy:	.res 1
_sl:	.res 1
_sh:	.res 1
_sw:	.res 1
_zn:	.res 1
_rq:	.res 1
_rdep:	.res 1
_rside:	.res 1
_wrow:	.res 1
_beat:	.res 1
_bn:	.res 1
_base:	.res 2
_rbend:	.res 2
_dx:	.res 2
_dy:	.res 2
_rx:	.res 2
_ry:	.res 2
stage:	.res 1
p:	.res 2
q:	.res 2
t0:	.res 1
t1:	.res 1
t2:	.res 1
xd:	.res 2
xx:	.res 3
	.segment "BSS"
_zend:	.res 44
_rh:	.res 40
_rt:	.res 40
_mid:	.res 44
_bgs:	.res 4
	.segment "CODE"
start:	sei
	cld
	lda #7
	sta $01			; stay in the 7800's own mode
	lda #$60
	sta CTRL
	lda #0
	sta $38
	ldx #$FF
	txs
	ldx #$40
	lda #0
:	sta 0,x
	inx
	bne :-
:	sta $1800,x
	sta $1900,x
	sta $1A00,x
	sta $1B00,x
	sta $1C00,x
	sta $1D00,x
	sta $1E00,x
	sta $1F00,x
	sta $2200,x
	sta $2300,x
	sta $2400,x
	sta $2500,x
	sta $2600,x
	sta $2700,x
	inx
	bne :-
	lda #$00
	sta sp
	lda #$28
	sta sp+1
	lda #>_first		; a list that is empty, with the interrupt that counts pictures
	sta $2C
	lda #<_first
	sta $30
	lda #>$B000
	sta CHARB
	lda #2
	sta _beat
:	bit $28			; wait for the end of a picture, then on
	bmi :-
:	bit $28
	bpl :-
	lda #$40
	sta CTRL
	jmp _main
_first:	.repeat 15
	.byte $0F,>empty,<empty
	.endrepeat
	.byte $80,>empty,<empty,$0F,>empty,<empty,$0F,>empty,<empty,$0F,>empty,<empty
empty:	.byte 0,0
; the end of a strip with the flag: 0: scene begins, 1: horizon, last: end of the picture
nmi:	pha
	txa
	pha
	tya
	pha
	cld
	bit $28
	ldx stage
	inc stage
	lda _beat
	and #2
	bne last		; nothing is shown now: every interrupt is the last one
	cpx #0
	bne @1
	ldy _bgs+3
	lda _bgs
	sta WSYNC
	sta BACK
	sty CTRL
	cpy #$43		; pages with letters: just this one interrupt
	beq last
	lda #>$A000		; signs of the maze
	sta CHARB
	jmp out
@1:	cpx #1
	bne last
	lda _bgs+1
	beq last
	sta WSYNC
	sta BACK
	jmp out
last:	lda #0
	sta stage
	sta BACK
	lda _beat
	and #2
	bne @2
	lda #$43
	sta CTRL
	lda #>$B000
	sta CHARB
@2:	inc _ticks
	bne :+
	inc _ticks+1
:	lda _beat
	lsr
	bcc out
	lda _ticks
	and #7
	beq @3
	cmp #4
	bne out
	lda #0
	sta $1A
	jmp out
@3:	lda _ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda _tunec,x
	sta $15
	lda _tunef,x
	sta $17
	lda #5
	sta $19
	txa
	and #1
	beq :+
	lda #8			; a hiss
	sta $16
	lda #2
	sta $18
	lda #3
	sta $1A
	jmp out
:	txa
	lsr
	lsr
	tay
	lda #6
	sta $16
	lda _bassf,y
	sta $18
	lda #6
	sta $1A
out:	pla
	tay
	pla
	tax
	pla
irq:	rti
_wait:	lda _ticks
:	cmp _ticks
	beq :-
	rts
_quiet:	lda #0
	sta $19
	sta $1A
	rts
_wipe:	lda #0
	ldy _bn
:	dey
	sta (_base),y
	bne :-
	rts
; every strip starts empty (zn strips)
_begin_strips:
	ldx _zn
	lda #0
:	dex
	sta _zend,x
	bne :-
	rts
; p: list of strip x
place:	lda #<DLS
	sta p
	lda #>DLS
	sta p+1
	lda _stride
	sta t0
	txa
	beq @3
	sta t1
@1:	lsr t1
	bcc @2
	clc
	lda p
	adc t0
	sta p
	lda p+1
	adc t2h
	sta p+1
@2:	asl t0
	rol t2h
	lda t1
	bne @1
	lda #0
	sta t2h
@3:	rts
	.segment "ZEROPAGE"
t2h:	.res 1
	.segment "CODE"
; ends every list
_end_strips:
	lda #0
	sta t2h
	lda #<DLS
	sta p
	lda #>DLS
	sta p+1
	ldx #0
@1:	ldy _zend,x
	iny
	lda #0
	sta (p),y
	clc
	lda p
	adc _stride
	sta p
	bcc :+
	inc p+1
:	inx
	cpx _zn
	bne @1
	rts
; an object into strip x: sl low part of the picture's place, a: high part
one:	sta _sh
	cpx _zn
	bcs @2
	jsr place
	lda _zend,x
	tay
	clc
	adc #6
	cmp _stride
	beq :+
	bcs @2
:	lda _sl
	sta (p),y
	iny
	lda _sw
	sta (p),y
	iny
	lda _sh
	sta (p),y
	iny
	lda _sx
	sta (p),y
	iny
	tya
	sta _zend,x
@2:	rts
; an object of 16 lines at sx, sy: in one strip or two. Where it has no lines MARIA reads empty places
_sprite:
	lda _sy
	lsr
	lsr
	lsr
	lsr
	tax
	lda _sy
	and #15
	clc
	adc #PICS
	jsr one
	lda _sy
	and #15
	beq @1
	inx
	clc
	adc #PICS-16
	jmp one
@1:	rts
; an object of rside lines in strips of 2, the first is sy. The picture stands at the top of its 16 lines
_slice:	ldx _sy
	lda #PICS+14
@1:	pha
	jsr one
	pla
	sec
	sbc #2
	inx
	dec _rside
	dec _rside
	bne @1
	rts
; the land: every line gets one of two lists that are in the cartridge
_landlist:
	lda _base
	sta p
	lda _base+1
	sta p+1
	ldx #0
	ldy #1
@1:	lda _landz,x
	clc
	adc _rq
	and #16
	beq :+
	lda #64
:	sta t0
	txa
	ora t0
	sty t1
	tay
	lda _landdhi,y
	sta t2
	lda _landdlo,y
	ldy t1
	iny
	sta (p),y
	dey
	lda t2
	sta (p),y
	iny
	iny
	iny
	bne :+
	inc p+1
:	inx
	cpx #64
	bne @1
	rts
; the road: 44 strips of 2 lines, each with grass, road and room for objects
_roadlist:
	lda #0
	sta xd
	sta xd+1
	sta xx
	sta xx+1
	lda #80
	sta xx+2
	clc
	lda _base
	adc #<(43*3)
	sta q
	lda _base+1
	adc #>(43*3)
	sta q+1
	lda #<(DLS+43*26)
	sta p
	lda #>(DLS+43*26)
	sta p+1
	ldx #43
@1:	ldy #0
	lda xd+1
	bpl :+
	dey
:	clc
	lda xx
	adc xd
	sta xx
	lda xx+1
	adc xd+1
	sta xx+1
	tya
	adc xx+2
	sta xx+2
	sta _mid,x
	clc
	lda xd
	adc _rbend
	sta xd
	lda xd+1
	adc _rbend+1
	sta xd+1
	ldy #0
	lda #<$9800
	sta (p),y
	ldy #4
	sta (p),y
	ldy #1
	lda #$60|12		; grass
	sta (p),y
	ldy #5
	sta (p),y
	ldy #2
	lda #>$9800
	sta (p),y
	ldy #6
	sta (p),y
	ldy #3
	lda #0
	sta (p),y
	ldy #7
	lda #80
	sta (p),y
	lda _roadz,x
	clc
	adc _rq
	sta t0
	and #8
	beq :+
	lda #44
:	sta t1
	txa
	clc
	adc t1
	sty t2
	tay
	lda _roadlo,y
	ldy #8
	sta (p),y
	txa
	clc
	adc t1
	tay
	lda _roadhi,y
	ldy #10
	sta (p),y
	lda _roadwb,x
	sta t1			; bytes
	lda #32
	sec
	sbc t1
	and #31
	ora #$40
	ldy #9
	sta (p),y
	asl t1			; 2 points a byte to the left of the middle
	lda _mid,x
	sec
	sbc t1
	ldy #11
	sta (p),y
	lda #12
	sta _zend,x
	ldy #1			; with the light grass or without
	lda t0
	and #16
	lsr
	clc
	adc p
	pha
	lda p+1
	adc #0
	sta (q),y
	iny
	pla
	sta (q),y
	sec
	lda q
	sbc #3
	sta q
	bcs :+
	dec q+1
	sec
:	lda p
	sbc #26
	sta p
	bcs :+
	dec p+1
:	dex
	bmi :+
	jmp @1
:	rts
; a ray: steps of an eighth of a field until a wall
_ray:	lda #0
	sta _rdep
	sta _rside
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
; one row of signs of the maze at base: wrow lines from the middle, bn 0 above, 8 below
_wallrow:
	ldy #39
	lda _bn
	lsr
	lsr
	lsr
	clc
	adc #64
	sta t0
@1:	lda _rh,y
	sec
	sbc _wrow
	beq @4
	bcc @4
	cmp #8
	bcc :+
	lda #8
	clc
:	adc _bn
	adc _rt,y
	sec
	sbc #1
	sta (_base),y
	dey
	bpl @1
	rts
@4:	lda t0
	sta (_base),y
	dey
	bpl @1
	rts
	.segment "VEC"
	.byte $FF,$47
	.word nmi,start,irq
