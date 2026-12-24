; CreatiVision: header, start and the fast drawing. No interrupts: the picture counter reads the video chip's status register.
	.setcpu "6502"
	.exportzp _tick,_va,_vn,_vp,_b8,_dx,_dy,_rx,_ry,_rdep,_rtyp,_cl,_cr,_cm,_cg,_ck8,_wrow
	.export _poll,_vaddr,_vcopy,_vfill,_land,_landline,__STARTUP__:absolute=1,_roadrow,_ray,_wallrow,_vput,_note,_rh,_rt,start,_rb
	.import _main,_sound,_maze
	.importzp sp
	.import __STACK__
VDATA=$3000
VCTL=$3001
VSTAT=$2001
	.segment "ZEROPAGE"
_tick:	.res 2
_va:	.res 2
_vn:	.res 1
_vp:	.res 2
_b8:	.res 8
_dx:	.res 2
_dy:	.res 2
_rx:	.res 2
_ry:	.res 2
_rdep:	.res 1
_rtyp:	.res 1
_cl:	.res 4
_cr:	.res 4
_cm:	.res 4
_cg:	.res 4
_ck8:	.res 4
_wrow:	.res 1
t0:	.res 1
t1:	.res 1
save:	.res 8
	.segment "BSS"
_rb:	.res 128
_rh=_rb
_rt=_rb+32
	.segment "SETUP"
	.word start,irq
	.res 4
	.byte 2,$C2,6,$FF,3,$36,7,1
	.res 4
	.word $F808		; reset: back to the console's own start
	.word irq
	.segment "ORDER"
	.byte $A5,$62,$18,$69
	.segment "CODE"
irq:	rti
start:	sei
	cld
	ldx #$FF
	txs
	inx
	txa
:	sta 0,x
	sta $200,x
	sta $300,x
	inx
	bne :-
	lda #<__STACK__
	sta sp
	lda #>__STACK__
	sta sp+1
	ldx #15
:	lda regs,x
	sta VCTL
	dex
	bpl :-
	jsr _main
:	jmp :-
regs:	.byte $87,1,$86,7,$85,$36,$84,3,$83,$FF,$82,6,$81,$C2,$80,2
_poll:	bit VSTAT
	bpl @2
	inc _tick
	bne @1
	inc _tick+1
@1:	jmp _sound
@2:	rts
_vaddr:	jsr _poll
	lda _va
	sta VCTL
	lda _va+1
	sta VCTL
	rts
_vput:	lda _va
	sta VCTL
	lda _va+1
	sta VCTL
	lda _b8
	nop
	sta VDATA
	rts
_vcopy:	ldy #0
:	lda (_vp),y
	sta VDATA
	iny
	cpy _vn
	bne :-
	rts
_vfill:	ldx _vn
	lda _b8
:	sta VDATA
	nop
	nop
	nop
	dex
	bne :-
	rts
_land:	ldy #32
:	.repeat 8,i
	lda _b8+i
	sta VDATA
	nop
	nop
	nop
	nop
	.endrepeat
	dey
	bne :-
	rts
; 32 signs of one line of land: the colour changes every time dx, counted up for every point, runs over
_landline:
	ldx #15			; from the middle to both edges
	ldy #16
	lda #0
	sta t0			; fraction
	sta save		; colour now, 0 or 1
	lda _dx			; the first half point
	lsr
	sta t0
@1:	lda #8
	sta save+1
	lda _dx
	clc
@2:	lda t0
	adc _dx
	sta t0
	lda save
	adc _dx+1
	sta save
	lsr
	ror save+2		; left half: lowest point first
	lda save
	lsr
	rol save+3
	clc
	dec save+1
	bne @2
	lda save+2
	eor #$FF
	sta _rb,x
	lda save+3
	sta _rb,y
	iny
	dex
	bpl @1
	rts
; one row of the road: first the colours of 4 pairs of lines in 32 columns, then out
_roadrow:
	ldy #0
@1:	sty t0
	tya
	tax
	lda _cl,y		; columns of grass
	sta t1
	beq @3
	lda _cg,y
@2:	sta _rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne @2
@3:	lda _ck8,y
	sta _rb,x
	inx
	inx
	inx
	inx
	lda _cr,y
	clc
	sbc _cl,y		; road
	sta t1
	beq @5
	bmi @5
	lda #$FE
@4:	sta _rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne @4
@5:	lda _ck8,y
	sta _rb,x
	inx
	inx
	inx
	inx
	lda #31
	sec
	sbc _cr,y
	beq @7
	sta t1
	lda _cg,y
@6:	sta _rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne @6
@7:	iny
	cpy #4
	bne @1
	ldx #0
@8:	lda _rb,x
	sta VDATA
	inx
	nop
	nop
	nop
	nop
	nop
	sta VDATA
	cpx #128
	bne @8
	jmp _poll
; a ray: steps of an eighth of a field until a wall
_ray:	lda #0
	sta _rdep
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
	ldx #$90
	.byte $2C
@2:	ldx #$80
	stx _rtyp
	cmp #1
	beq @3
	txa
	ora #$20
	sta _rtyp
@3:	rts
; one row of the maze: from the height of the wall in every column
_wallrow:
	lda _rdep
	asl
	asl
	asl
	sta t0			; 0 or 8: upper or lower half
	ldy #0
@1:	sec
	lda _rh,y
	sbc _wrow
	bcc @4
	beq @4
	cmp #8
	bcc @2
	lda #8
@2:	clc
	adc t0
	adc _rt,y
	sec
	sbc #1
@3:	sta VDATA
	iny
	cpy #32
	bne @1
	rts
@4:	lda _rdep
	clc
	adc #192
	jmp @3
_note:	jmp $FE77		; the console's own way to its sound chip
