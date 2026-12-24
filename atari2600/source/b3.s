; bank 3: BATTLE: a walk through the maze. The rays are followed in the dark lines of nine pictures, then the new view is put up
	.include "com.inc"
	.zeropage
	.org own
b0:	.res 11			; the view: 11 rows of 40 squares, row 0 is next to the middle. b0: both outer parts
b1:	.res 11
b2:	.res 11
b3:	.res 11
b4:	.res 11
hn:	.res 20			; height of each column
mask:	.res 5			; which squares belong to walls that run the other way
xl:	.res 1			; the walker ...
xh:	.res 1
yl:	.res 1
yh:	.res 1
rl:	.res 4			; ... and the robot, the same way
yaw:	.res 1
turn:	.res 1
rdir:	.res 1
rayx:	.res 2
rayy:	.res 2
dx:	.res 2
dy:	.res 2
ycell:	.res 1
dep:	.res 1
col:	.res 1
slice:	.res 1
boxx:	.res 1			; the robot on the screen, 255: not to be seen
siz:	.res 1
	.assert *<=$F9,error,"too much memory used"
p0=t2
	.code
	.org comend
main:	lda #0
	ldx #0
@1:	sta own,x
	inx
	cpx #104
	bne @1
	sta tick
	sta prog
	sta step
	sta step+1
	lda #4
	sta rs
	sta rs+1
	lda #128
	sta xl
	sta yl
	sta rl
	sta rl+2
	lda #1
	sta xh
	sta yh
	sta rl+3
	lda #4
	sta rl+1
	lda #255
	sta boxx
frame:	jsr top
	jsr work
	jsr light
	jsr head
	lda #0
	sta REFP0
	lda siz
	tax
	lda ncopy,x
	sta NUSIZ0
	lda colr,x
	sta COLUP0
	lda boxx
	cmp #160
	bcc @1
	lda #0
@1:	setx 0
	lda #$26
	sta COLUPF
	lda boxx		; which picture
	ldx siz
	cmp #160
	bcc @2
	ldx #3
@2:	lda plo,x
	sta p0
	lda phi,x
	sta p0+1
	lda p0			; the lines are counted from below, 52 is the lowest one of the robot
	sec
	sbc #52
	sta p0
	bcs @3
	dec p0+1
@3:	lda #$90
	sta WSYNC
	sta HMOVE
	sta COLUBK
	ldy #167
	ldx #10
.macro squares
	sta WSYNC
	lda b0,x
	sta PF0
	lda b1,x
	sta PF1
	lda b2,x
	sta PF2
	lda b0,x
	asl
	asl
	asl
	asl
	sta PF0
	lda b3,x
	sta PF1
	lda b4,x
	sta PF2
.endmacro
u1:	squares
	dey
	ldx rowof,y
	cpy #115
	bne u1
u2:	squares
	lda (p0),y
	sta GRP0
	dey
	ldx rowof,y
	cpy #90
	bne u2
mid:	sta WSYNC
	lda #$FF
	sta PF0
	sta PF1
	sta PF2
	lda #$F2
	sta COLUBK
	lda (p0),y
	sta GRP0
	dey
	ldx rowof,y
	cpy #76
	bne mid
l1:	squares
	lda (p0),y
	sta GRP0
	dey
	ldx rowof,y
	cpy #51
	bne l1
	lda #0
l2:	squares
	dey
	ldx rowof,y
	cpy #$FF
	bne l2
	lda #0
	sta WSYNC
	sta COLUBK
	sta PF0
	sta PF1
	sta PF2
	sta GRP0
	jsr dark
	barstep
	inc step
	bne @7
	inc step+1
@7:	jsr work
	jsr dend
	lda step
	cmp #<630
	bne @8
	lda step+1
	cmp #>630
	bne @8
	ldx #0
	jmp goto
@8:	jmp frame
ncopy:	.byte 7,5,0
colr:	.byte $0E,$0C,$0A
plo:	.byte <rob0,<rob1,<rob2,<none
phi:	.byte >rob0,>rob1,>rob2,>none
rowof:	.repeat 11,I
	.res 7,10-I
	.endrepeat
	.res 14,0
	.repeat 11,I
	.res 7,I
	.endrepeat
	.byte 10
; ---- the work in the dark lines, called twice in a picture: slices 0: step, 1 to 15: rays, 16, 17: put up the view
SL=20			; twice the number of pictures for a step
work:	lda slice
	inc slice
	cmp #0
	bne @1
	jmp walk
@1:	cmp #1
	bne @6
	jmp look
@6:	cmp #SL-3
	bcs @2
	jmp rays
@2:	beq @3
	cmp #SL-2
	beq @5
	lda #0
	sta slice
	ldx #10			; the last row a picture later
	lda #11
	bne build
@5:	ldx #4
	lda #10
	bne build
@3:	ldx col			; were all rays ready?
	cpx #20
	bcs @4
	sta late
@4:	ldx #0
	lda #4
build:	sta t0
bl:	lda #0
.macro colbit c
	cpx hn+c
	rol t1
	cpx hn+c
	rol t1
.endmacro
	colbit 1
	colbit 0
	colbit 11
	colbit 10
	lda t1
	eor #$FF
	sta b0,x
	colbit 2
	colbit 3
	colbit 4
	colbit 5
	lda t1
	eor #$FF
	sta b1,x
	colbit 9
	colbit 8
	colbit 7
	colbit 6
	lda t1
	eor #$FF
	sta b2,x
	colbit 12
	colbit 13
	colbit 14
	colbit 15
	lda t1
	eor #$FF
	sta b3,x
	colbit 19
	colbit 18
	colbit 17
	colbit 16
	lda t1
	eor #$FF
	sta b4,x
	txa
	lsr
	bcc @1
	lda b0,x
	and mask
	sta b0,x
	lda b1,x
	and mask+1
	sta b1,x
	lda b2,x
	and mask+2
	sta b2,x
	lda b3,x
	and mask+3
	sta b3,x
	lda b4,x
	and mask+4
	sta b4,x
@1:	inx
	cpx t0
	beq @2
	jmp bl
@2:	rts
; rays, as long as there is time. rayx: fields and 256ths. rayy: 16 times that, so that its field stands in the high half
rays:	ldx col
	cpx #20
	bcs @9
	lda dep			; -1: the next ray has yet to be set up, which takes longer
	bpl @1
	lda INTIM
	cmp #8
	bcc @9
	jmp newray
@1:	lda INTIM
	cmp #4
	bcc @9
	inc dep
	inc dep
	clc
	lda rayx
	adc dx
	sta rayx
	lda rayx+1
	adc dx+1
	sta rayx+1
	ora ycell
	tay
	lda maze,y
	bne hit0
	clc
	lda rayy
	adc dy
	sta rayy
	lda rayy+1
	adc dy+1
	sta rayy+1
	and #$F0
	sta ycell
	ora rayx+1
	tay
	lda maze,y
	bne hit1
	lda dep
	cmp #48
	bne @1
	beq hit0
@9:	rts
hit1:	ldx col
	ldy mbyte,x
	lda mask,y
	and mbits,x
	sta mask,y
hit0:	ldx col
	ldy dep
	lda tall,y
	sta hn,x
	tya
	jsr sum
	inc col
	lda #$FF
	sta dep
	jmp rays
newray:	lda yaw			; the way of the next ray, from a table: across, and the same a quarter back for down
	jsr part
	sta dx
	asl
	tya
	bcc @1
	lda #$FF
@1:	sta dx+1
	lda yaw
	sec
	sbc #8
	and #31
	jsr part
	jsr by16
	sta dy
	sty dy+1
	lda xl
	sta rayx
	lda xh
	sta rayx+1
	lda yl
	jsr by16
	sta rayy
	tya
	and #15
	sta rayy+1
	lda yh
	asl
	asl
	asl
	asl
	sta ycell
	ora rayy+1
	sta rayy+1
	lda #0
	sta dep
	jmp rays
by16:	pha			; a with its sign, times 16: a and y
	cmp #$80
	ror
	cmp #$80
	ror
	cmp #$80
	ror
	cmp #$80
	ror
	tay
	pla
	asl
	asl
	asl
	asl
	rts
part:	tax
	lda rowlo,x
	clc
	adc col
	sta t0
	lda rowhi,x
	adc #0
	sta t1
	ldy #0
	lda (t0),y
	rts
mbyte:	.byte 0,0,1,1,1,1,2,2,2,2,0,0,3,3,3,3,4,4,4,4
mbits:	.byte $CF,$3F,$3F,$CF,$F3,$FC,$FC,$F3,$CF,$3F,$FC,$F3,$3F,$CF,$F3,$FC,$FC,$F3,$CF,$3F
; thing x (0 walker, 4 robot) goes in direction a. Carry set: a wall
SPEED=40
go:	sta t0
	and #1
	asl
	sta t1
	txa
	ora t1
	tay			; the place that changes
	lda t0
	and #2
	bne @1
	lda xl,y
	clc
	adc #100+SPEED
	lda xl+1,y
	adc #0
	jmp @2
@1:	lda xl,y
	sec
	sbc #100+SPEED
	lda xl+1,y
	sbc #0
@2:	sta t2
	lda t1
	bne @3
	lda xl+3,x
	asl
	asl
	asl
	asl
	ora t2
	jmp @4
@3:	lda t2
	asl
	asl
	asl
	asl
	ora xl+1,x
@4:	tax
	lda maze,x
	bne @6
	lda t0
	and #2
	bne @5
	lda xl,y
	clc
	adc #SPEED
	sta xl,y
	lda xl+1,y
	adc #0
	sta xl+1,y
	clc
	rts
@5:	lda xl,y
	sec
	sbc #SPEED
	sta xl,y
	lda xl+1,y
	sbc #0
	sta xl+1,y
	clc
	rts
@6:	sec
	rts
; a step of the walker and of the robot, and where the robot is seen
walk:	lda turn
	beq @1
	dec turn
	inc yaw
	lda yaw
	and #31
	sta yaw
	jmp @3
@1:	lda yaw
	lsr
	lsr
	lsr
	ldx #0
	jsr go
	bcc @3
	lda #8			; a quarter round, twice if there is a wall too
	sta turn
@3:	lda rdir
	ldx #4
	jsr go
	bcc @4
	jsr rnd
	and #3
	sta rdir
@4:	lda xl
	jsr sum
	lda yl
	jsr sum
	lda rl
	jsr sum
	lda rl+2
	jsr sum
	lda #20			; no rays yet
	sta col
	rts
look:	jsr seen
	lda #0
	sta col
	lda #$FF
	ldx #4
@5:	sta mask,x
	dex
	bpl @5
	jmp newray
; where the robot stands from here: turned by the yaw
seen:	lda #255
	sta boxx
	ldx #0			; both ways in 16ths of a field
	jsr away
	bcs far
	sta dx
	ldx #2
	jsr away
	bcs far
	sta dy
	ldx yaw
	lda sin32+8,x
	ldy dx
	jsr mul
	sta rayx
	ldx yaw
	lda sin32,x
	ldy dy
	jsr mul
	clc
	adc rayx
	bmi far
	cmp #5
	bcc far
	sta dep			; how far ahead, in 8ths of a field
	ldx yaw
	lda sin32+8,x
	ldy dy
	jsr mul
	sta rayx
	ldx yaw
	lda sin32,x
	ldy dx
	jsr mul
	eor #$FF
	sec
	adc rayx
	sta rayx		; how far to the right
	bpl @1
	eor #$FF
	clc
	adc #1
@1:	cmp dep
	bcs far
	jmp seen2
far:	lda step		; now and then it is put near the walker again
	and #$70
	cmp #$40
	bne @9
	lda yaw
	lsr
	lsr
	lsr
	sta rdir
	ldx #3
@2:	lda xl,x
	sta rl,x
	dex
	bpl @2
	lda #4
	sta rayx
@3:	lda rdir
	ldx #4
	jsr go
	dec rayx
	bne @3
@9:	rts
seen2:	ldx #0			; 80 times right by ahead: 7 bits
	stx t0
	sta t1
	ldy #7
@1:	asl t1
	lda t1
	cmp dep
	bcc @2
	sbc dep
	sta t1
@2:	rol t0
	dey
	bne @1
	lda t0			; 128 is the whole angle of 45 degrees, the view has 36
	cmp #90
	bcs @9
	lsr
	sta t1
	lsr
	lsr
	clc
	adc t1
	sta t1
	lda t0
	lsr
	lsr
	clc
	adc t1
	bit rayx
	bpl @3
	eor #$FF
	clc
	adc #1
@3:	clc
	adc #80
	sta t1
	ldx #0
	lda dep
	cmp #11
	bcc @4
	inx
	cmp #20
	bcc @4
	inx
@4:	stx siz
	lda t1
	sec
	sbc wide,x
	cmp #150
	bcs @9
	sta boxx
@9:	rts
wide:	.byte 16,8,4
; the way from the walker to the robot in one direction, 8ths of a field times 2; carry: too far
away:	lda rl,x
	sec
	sbc xl,x
	sta t0
	lda rl+1,x
	sbc xl+1,x
	sta t1
	clc
	adc #7
	cmp #14
	bcs @1
	lda t0			; the middle 8 bits of 16
	lsr t1
	ror
	lsr t1
	ror
	lsr t1
	ror
	lsr t1
	ror
	clc
@1:	rts
; a: -63 to 63, y: -128 to 127, result a: product by 128
mul:	sta t0
	sty t1
	eor t1
	php
	lda t0
	bpl @1
	eor #$FF
	clc
	adc #1
	sta t0
@1:	lda t1
	bpl @2
	eor #$FF
	clc
	adc #1
	sta t1
@2:	lda #0
	ldy #8
@3:	lsr t0
	bcc @4
	clc
	adc t1
@4:	ror
	dey
	bne @3
	asl			; by 256 came out, by 128 is wanted
	plp
	bpl @5
	eor #$FF
	clc
	adc #1
@5:	rts
	.include "t3.inc"
	.include "end.inc"
