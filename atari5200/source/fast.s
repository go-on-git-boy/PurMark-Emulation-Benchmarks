; the chips, the interrupt for every picture and the fast drawing
	.setcpu "6502"
	.include "machine.inc"
	.exportzp _ticks,_bx,_by,_bn,_bw,_beat,_bp,_dx,_dy,_rx,_ry,_base,_rcx,_rbend,_rq,_rdep,_rside,_dl
	.exportzp _stage
	.export _pri,_cols,_rh,_rc,_mid,_row0,_start_chips,_wait,_blit,_wipe,_fillv,_invert,_ray,_columns,_landlist,_roadlist,_show,_quiet,start,__STARTUP__:absolute=1
	.import _main,_maze,_tune,_bass,_landz,_landx,_landp,_roadz
	.importzp sp
	.import __STACK__,__BSS_RUN__,__BSS_SIZE__
	.segment "ZEROPAGE"
_ticks:	.res 2
_bx:	.res 1
_by:	.res 1
_bn:	.res 1
_bw:	.res 1
_beat:	.res 1
_stage:	.res 1
_bp:	.res 2
_dx:	.res 2
_dy:	.res 2
_rx:	.res 2
_ry:	.res 2
_base:	.res 2
_rcx:	.res 2
_rbend:	.res 2
_rq:	.res 1
_rdep:	.res 1
_rside:	.res 1
_dl:	.res 2
p:	.res 2
q:	.res 2
t0:	.res 1
t1:	.res 1
t2:	.res 1
xd:	.res 2
xx:	.res 2
	.segment "BSS"
_cols:	.res 16
_pri:	.res 1
_rh:	.res 40
_rc:	.res 40
_mid:	.res 44
_row0:	.res 1
	.segment "CODE"
start:	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	sta IRQEN
	ldx #$FF
	txs
	ldx #ZPFREE
:	sta 0,x
	inx
	bne :-
	ldx #0
:	sta $0500,x
	sta $0600,x
	sta $0700,x
	inx
	bne :-
	lda #<__STACK__
	sta sp
	lda #>__STACK__
	sta sp+1
	jmp _main
_start_chips:
	ldx #0
	txa
:	sta GTIA,x
	inx
	cpx #$1D
	bne :-
	lda #$0C
	sta CHBASE
	lda #2
	sta CHACTL
	lda #0
	sta HSCROL
	sta VSCROL
	lda #3
	sta POKEY+15		; sound on
	lda #0
	sta POKEY+8
	lda #<vbi
	sta VBIV
	lda #>vbi
	sta VBIV+1
	lda #<dli
	sta DLIV
	lda #>dli
	sta DLIV+1
	lda #$40
	sta NMIEN
	rts
_show:	sta DLISTL
	stx DLISTL+1
	rts
_wait:	lda _ticks
:	cmp _ticks
	beq :-
	rts
; every picture: colours of the top line, the counter, the music. The 800's ROM has saved A, X, Y, the 5200's hasn't
vbi:
	.if SAVE
	pha
	txa
	pha
	tya
	pha
	.endif
	cld
	lda #0
	sta _stage
	sta COLBK
	sta COLPF2
	sta COLPF0
	lda #1
	sta PRIOR
	lda #$0E
	sta COLPF1
	inc _ticks
	bne :+
	inc _ticks+1
:	lda _beat
	beq @2
	lda _ticks
	and #7
	beq @1
	lda _ticks
	and #3
	bne @2
	lda #0
	sta POKEY+5
	jmp @2
@1:	lda _ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda _tune,x
	sta POKEY+0
	lda #$A5
	sta POKEY+1
	txa
	lsr
	lsr
	tay
	lda _bass,y
	sta POKEY+2
	lda #$A4
	sta POKEY+3
	lda #8
	sta POKEY+4
	txa
	and #3
	cmp #1
	lda #$84
	bcs :+
	lda #$88
:	sta POKEY+5
@2:	pla
	tay
	pla
	tax
	pla
	rti
; four new colours at a line
dli:	pha
	txa
	pha
	ldx _stage
	lda _cols,x
	sta WSYNC
	sta COLBK
	lda _cols+1,x
	sta COLPF0
	lda _cols+2,x
	sta COLPF1
	lda _cols+3,x
	sta COLPF2
	inx
	inx
	inx
	inx
	stx _stage
	lda _pri
	sta PRIOR
	pla
	tax
	pla
	rti
_quiet:	lda #0
	ldx #8
:	sta POKEY,x
	dex
	bpl :-
	rts
_wipe:	lda #0
	ldy _bn
:	dey
	sta (_base),y
	bne :-
	rts
_fillv:	lda _bw
	ldy _bn
:	dey
	sta (_base),y
	bne :-
	rts
; the land: 64 lines of 64 bytes, and once more with the colours changed over
_invert:
	lda #<_landp
	sta p
	lda #>_landp
	sta p+1
	lda #0
	sta q
	lda #$10
	sta q+1
	ldx #16
	ldy #0
@1:	lda (p),y
	sta (q),y
	pha
	lda q+1
	eor #$30		; 10xx to 20xx
	sta q+1
	pla
	eor #$55
	sta (q),y
	lda q+1
	eor #$30
	sta q+1
	iny
	bne @1
	inc p+1
	inc q+1
	dex
	bne @1
	rts
; a picture of bw bytes and bn lines at bx, by of a bitmap of 40 bytes a line; without a picture: empty
_blit:	ldy _by
	lda ylo,y
	clc
	adc _base
	sta p
	lda yhi,y
	adc _base+1
	sta p+1
	lda _bx
	lsr
	lsr
	clc
	adc p
	sta p
	bcc :+
	inc p+1
:	ldx _bn
	lda _bp
	sta q
	lda _bp+1
	sta q+1
	beq @5
@1:	ldy _bw
	dey
@2:	lda (q),y
	beq @3
	ora (p),y
	sta (p),y
@3:	dey
	bpl @2
	clc
	lda q
	adc _bw
	sta q
	bcc :+
	inc q+1
	clc
:	lda p
	adc #40
	sta p
	bcc :+
	inc p+1
:	dex
	bne @1
	rts
@5:	ldy _bw
	dey
	lda #0
@6:	sta (p),y
	dey
	bpl @6
	clc
	lda p
	adc #40
	sta p
	bcc :+
	inc p+1
:	dex
	bne @5
	rts
ylo:	.repeat 192,i
	.byte <(i*40)
	.endrepeat
yhi:	.repeat 192,i
	.byte >(i*40)
	.endrepeat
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
; 40 columns of the maze, 36 rows up and 36 down from the middle
_columns:
	clc
	lda _base
	adc #<(35*40)
	sta p
	lda _base+1
	adc #>(35*40)
	sta p+1
	lda _base
	adc #<(36*40)
	sta q
	lda _base+1
	adc #>(36*40)
	sta q+1
	lda #0
	sta t0			; row, from the middle
@1:	lsr
	lsr
	lsr
	sta t1			; ceiling: brighter to the edge
	asl
	asl
	asl
	asl
	ora t1
	sta t2
	ldy #39
@2:	lda _rh,y
	cmp t0
	beq @3
	bcs @4
@3:	lda t2
	lsr
	and #$77
	sta (p),y
	lda t2
	sta (q),y
	dey
	bpl @2
	bmi @5
@4:	lda _rc,y
	sta (p),y
	sta (q),y
	dey
	bpl @2
@5:	sec
	lda p
	sbc #40
	sta p
	bcs :+
	dec p+1
	clc
:	clc
	lda q
	adc #40
	sta q
	bcc :+
	inc q+1
:	inc t0
	lda t0
	cmp #36
	bne @1
	rts
; the land: every line of the list gets one of two pictures, by how far it is
_landlist:
	lda _dl
	sta p
	lda _dl+1
	sta p+1
	ldx #0
	ldy #2
@1:	lda _landz,x
	clc
	adc _rq
	and #16
	beq :+
	lda #$10
:	sta t0
	txa
	lsr
	lsr
	clc
	adc #$10
	adc t0
	sta (p),y
	tya
	clc
	adc #3
	tay
	bcc :+
	inc p+1
:	inx
	cpx #64
	bne @1
	rts
; the road: from the nearest line the middle moves more and more. Two lines each show one of four pictures, moved by whole bytes
_roadlist:
	lda #0
	sta xd
	sta xd+1
	lda #24
	sta xx			; middle in double points, 16 bits after the point in rcx
	clc
	lda _dl
	adc #<(43*6)
	sta p
	lda _dl+1
	adc #>(43*6)
	sta p+1
	ldx #43
@1:	ldy #0
	lda xd+1
	bpl :+
	dey
:	clc
	lda _rcx
	adc xd
	sta _rcx
	lda _rcx+1
	adc xd+1
	sta _rcx+1
	tya
	adc xx
	sta xx
	clc
	lda xd
	adc _rbend
	sta xd
	lda xd+1
	adc _rbend+1
	sta xd+1
	lda xx
	bpl @2
	lda #0
	beq @3
@2:	cmp #48
	bcc @3
	lda #47
@3:	sta _mid,x
	lsr
	adc #0			; odd: the picture that is one to the right, a byte further left
	sta t1			; bytes to move
	lda _roadz,x
	clc
	adc _rq
	and #16
	beq :+
	lda #$16
:	sta t2
	txa
	asl
	asl
	asl
	asl
	asl
	asl
	ora t1
	ldy #1
	sta (p),y
	ldy #4
	sta (p),y
	txa
	lsr
	lsr
	clc
	adc #$10
	adc t2
	sta t2
	lda _mid,x
	lsr
	bcc :+
	lda t2
	adc #$0A
	sta t2
:	lda t2
	ldy #2
	sta (p),y
	ldy #5
	sta (p),y
	sec
	lda p
	sbc #6
	sta p
	bcs :+
	dec p+1
:	dex
	bmi :+
	jmp @1
:	rts
