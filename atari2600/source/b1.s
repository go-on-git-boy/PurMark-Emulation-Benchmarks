; bank 1: RACE: a road with bends, two cars on it that stay behind and pull aside
	.include "com.inc"
	.zeropage
	.org own
dl:	.res 2			; how far away, low and high part
dh:	.res 2
lane:	.res 2			; 0 left, 1 middle, 2 right
cy:	.res 2			; the row on the screen
cx:	.res 2
cz:	.res 2			; size
pos:	.res 1
bend:	.res 1			; 0 to 8, 4 is straight
want:	.res 1
hl:	.res 2
hc:	.res 2
p0:	.res 2
p1:	.res 2
	.code
	.org comend
main:	lda #0
	ldx #0
@1:	sta own,x
	inx
	cpx #40
	bne @1
	sta tick
	sta prog
	sta step
	sta step+1
	lda #2
	sta rs
	sta rs+1
	lda #4
	sta bend
	sta want
	lda #100
	sta dh
	lda #220
	sta dh+1
	lda #2
	sta lane+1
frame:	jsr top
	jsr sim
	jsr light
	jsr head
	lda #$9A
	sta WSYNC
	sta COLUBK
	lda bend		; times 3
	asl
	adc bend
	sta t2
	tay
	lda topx,y
	setx 2
	ldy t2
	lda topx+1,y
	setx 3
	ldy t2
	lda topx+2,y
	setx 4
	lda cx
	setx 0
	lda cx+1
	setx 1
	sta WSYNC
	sta HMOVE
	ldx cz
	lda csize,x
	sta NUSIZ0
	ldx cz+1
	lda csize,x
	sta NUSIZ1
	lda #$11
	sta CTRLPF
	lda #$56
	sta COLUPF
	lda #$0E
	sta COLUP0
	lda #$1E
	sta COLUP1
	sta WSYNC		; which rows show the cars: the picture's place less the row
	ldx cz
	lda carlo,x
	clc
	adc #<cars
	sta p0
	lda carhi,x
	adc #>cars
	sta p0+1
	lda p0
	sec
	sbc cy
	sta p0
	bcs @2
	dec p0+1
@2:	sta WSYNC
	ldx cz+1
	lda carlo,x
	clc
	adc #<cars
	sta p1
	lda carhi,x
	adc #>cars
	sta p1+1
	lda p1
	sec
	sbc cy+1
	sta p1
	bcs @3
	dec p1+1
@3:	sta WSYNC
	ldx bend		; the tables of this bend
	lda lrlo,x
	sta hl
	lda lrhi,x
	sta hl+1
	lda mmlo,x
	sta hc
	lda mmhi,x
	sta hc+1
	ldy #9
@4:	sta WSYNC
	dey
	bne @4
	ldy #11			; hills
@5:	sta WSYNC
	lda hill0,y
	sta PF0
	lda hill1,y
	sta PF1
	lda hill2,y
	sta PF2
	sta WSYNC
	dey
	bpl @5
	sta HMCLR
	ldy #59
	ldx #0
	lda #$C6
	sta WSYNC
	sta HMOVE
	sta COLUBK
	lda #0
	sta PF0
	sta PF1
	sta PF2
	lda #2
	sta ENAM0
	sta ENAM1
	lda #$0E
	sta COLUPF
	lda roadz,y
	clc
	adc pos
	and #16
	tax
road:	sta WSYNC
	sta HMOVE
	lda (p0),y
	sta GRP0
	lda (p1),y
	sta GRP1
	lda dash,x
	sta ENABL
	lda gcol,x
	sta t1
	lda roadz-1,y
	clc
	adc pos
	and #16
	tax
	sta HMCLR
	lda t1
	sta WSYNC
	sta HMOVE
	sta COLUBK
	dey
	lda (hl),y
	sta HMM0
	asl
	asl
	asl
	asl
	sta HMM1
	lda (hc),y
	sta HMBL
	cpy #$FF
	bne road
	lda #0
	sta WSYNC
	sta COLUBK
	sta GRP0
	sta GRP1
	sta ENAM0
	sta ENAM1
	sta ENABL
	jsr dark
	barstep
	inc step
	bne @7
	inc step+1
@7:	jsr move
	jsr dend
	lda step
	cmp #<630
	bne @8
	lda step+1
	cmp #>630
	bne @8
	ldx #2
	jmp goto
@8:	jmp frame
gcol:	.byte $C4
	.res 15
	.byte $C6
dash:	.byte 0
	.res 15
	.byte 2
csize:	.byte $15,$15,$10,$10
speed:	.byte $60,$90
; where the cars are on the screen
sim:	ldx #1
@1:	ldy #0			; the first row that is as far as the car
	lda dh,x
@2:	cmp roadz,y
	bcc @3
	beq @3
	iny
	cpy #59
	bne @2
@3:	sty cy,x
	lda #0
	cpy #10
	bcc @4
	lda #1
	cpy #30
	bcc @4
	lda #2
	cpy #46
	bcc @4
	lda #3
@4:	sta cz,x
	sty t2
	ldy bend
	lda cenlo,y
	sta t0
	lda cenhi,y
	sta t1
	ldy t2
	lda (t0),y
	sta t2
	lda lane,x
	beq @5
	cmp #1
	beq @6
	lda t2
	clc
	adc half,y
	jmp @7
@5:	lda t2
	sec
	sbc half,y
	jmp @7
@6:	lda t2
@7:	ldy cz,x
	sec
	sbc chalf,y
	sta cx,x
	dex
	bpl @1
	rts
chalf:	.byte 8,8,4,4
; one step: the road runs, cars come nearer, change lanes, bends come and go
move:	lda pos
	clc
	adc #3
	sta pos
	ldx #1
@1:	lda dl,x
	sec
	sbc speed,x
	sta dl,x
	lda dh,x
	sbc #0
	sta dh,x
	cmp #3
	bcs @2
	lda #250
	sta dh,x
	jsr lanes
	jmp @3
@2:	txa
	asl
	asl
	asl
	asl
	eor step
	and #63
	bne @3
	jsr lanes
@3:	dex
	bpl @1
	lda dh			; never two in one place
	sec
	sbc dh+1
	clc
	adc #14
	cmp #28
	bcs @4
	lda lane
	cmp lane+1
	bne @4
	tay
	lda other,y
	sta lane+1
@4:	lda step
	and #15
	bne @6
	lda bend
	cmp want
	beq @5
	bcs @8
	inc bend
	bne @6
@8:	dec bend
	jmp @6
@5:	jsr rnd
	and #7
	sta want
	lda rs+1
	and #1
	clc
	adc want
	sta want
@6:	lda step
	and #1
	tax
	lda dh,x
	jsr sum
	lda cx,x
	jsr sum
	lda bend
	jmp sum
lanes:	jsr rnd
	and #3
	tay
	lda pick,y
	sta lane,x
	rts
pick:	.byte 0,1,2,1
other:	.byte 1,2,0
	.include "t1.inc"
	.include "end.inc"
