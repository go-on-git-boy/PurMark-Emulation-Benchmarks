; bank 1: RACE: a road with bends, four cars on it that stay behind and pull aside.
; The road takes three of the five movable things of the chip, so two cars are shown in one picture and two in the next
	.include "com.inc"
	.zeropage
	.org own
dl:	.res 4			; how far away, low and high part
dh:	.res 4
lane:	.res 4			; 0 left, 1 middle, 2 right
sd:	.res 2			; the same of the two that are shown now
slane:	.res 2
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
	sta lane+2
	lda #160
	sta dh+2
	lda #40
	sta dh+3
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
speed:	.byte $60,$90,$78,$A8
; where the cars are on the screen
sim:	lda step
	and #1
	asl
	tax
	lda dh,x
	sta sd
	lda dh+1,x
	sta sd+1
	lda lane,x
	sta slane
	lda lane+1,x
	sta slane+1
	ldx #1
@1:	ldy #0			; the first row that is as far as the car
	lda sd,x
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
	lda slane,x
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
	ldx #3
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
	ldx #0			; never two of a pair in one place
	jsr apart
	ldx #2
	jsr apart
	lda step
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
	and #3
	tax
	lda dh,x
	jsr sum
	lda step
	and #1
	tax
	lda cx,x
	jsr sum
	lda bend
	jmp sum
apart:	lda dh,x
	sec
	sbc dh+1,x
	clc
	adc #14
	cmp #28
	bcs @4
	lda lane,x
	cmp lane+1,x
	bne @4
	tay
	lda other,y
	sta lane+1,x
@4:	rts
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
