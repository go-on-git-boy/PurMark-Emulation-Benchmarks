; bank 2: CROWD: six floors, two sorts of figures on each, one to three of a kind
	.include "com.inc"
	.zeropage
	.org own
N=12
ax:	.res N
vx:	.res N
tm:	.res N
gl:	.res N
hop:	.res 6
bi:	.res 1
p0:	.res 2
p1:	.res 2
	.code
	.org comend
main:	lda #0
	ldx #0
@1:	sta own,x
	inx
	cpx #72
	bne @1
	sta tick
	sta prog
	sta step
	sta step+1
	lda #3
	sta rs
	sta rs+1
	ldx #N-1
@2:	jsr rnd
	and #127
	sta ax,x
	jsr rnd
	sta tm,x
	and #3
	tay
	lda sp,y
	sta vx,x
	dex
	bpl @2
frame:	jsr top
	jsr sim
	jsr light
	jsr head
	lda #0
	sta bi
	lda #$82
	sta COLUBK
strip:	ldx bi
	sta WSYNC
	lda #$82
	sta COLUBK
	lda gl,x
	sta p0
	lda gl+6,x
	sta p1
	lda #>man
	sta p0+1
	sta p1+1
	lda nz0,x
	sta NUSIZ0
	lda nz1,x
	sta NUSIZ1
	lda co0,x
	sta COLUP0
	lda co1,x
	sta COLUP1
	lda vx,x
	sta REFP0
	lda vx+6,x
	sta REFP1
	lda ax,x
	setx 0
	ldx bi
	lda ax+6,x
	setx 1
	ldy #19
	sta WSYNC
	sta HMOVE
@3:	sta WSYNC
	lda (p0),y
	sta GRP0
	lda (p1),y
	sta GRP1
	dey
	bpl @3
	lda #$C8
	sta WSYNC
	sta COLUBK
	lda #0
	sta GRP0
	sta GRP1
	lda #$24
	sta WSYNC
	sta COLUBK
	sta WSYNC
	lda #$22
	sta WSYNC
	sta COLUBK
	inc bi
	lda bi
	cmp #6
	beq @4
	jmp strip
@4:
	lda #0
	sta WSYNC
	sta COLUBK
	jsr dark
	barstep
	inc step
	bne @7
	inc step+1
@7:	jsr dend
	lda step
	cmp #<630
	bne @8
	lda step+1
	cmp #>630
	bne @8
	ldx #3
	jmp goto
@8:	jmp frame
sp:	.byte 1,$FF,1,$FF
nz0:	.byte 3,6,1,3,6,2
nz1:	.byte 2,1,6,3,2,6
co0:	.byte $1C,$9C,$3A,$CC,$5C,$1A
co1:	.byte $4C,$2A,$0E,$9A,$1E,$AC
; one step: run, hop, turn round where two meet
sim:	ldx #N-1
@1:	inc tm,x
	lda step		; two of three steps are walked
	and #1
	bne @3
	lda ax,x
	clc
	adc vx,x
	cmp #160
	bcc @2
	cmp #200
	lda #0
	bcc @2
	lda #159
@2:	sta ax,x
@3:	lda tm,x
	lsr
	lsr
	lsr
	and #3
	tay
	lda frm,y
	sta gl,x
	dex
	bpl @1
	ldx #5
@4:	lda hop,x
	beq @5
	dec hop,x
	lsr
	tay
	lda gl,x		; the first sort hops
	sec
	sbc jump,y
	sta gl,x
	jmp @7
@5:	lda ax,x
	sec
	sbc ax+6,x
	clc
	adc #8
	cmp #16
	bcs @7
	lda #15
	sta hop,x
	jsr rnd
	and #1
	tay
	lda sp,y
	sta vx,x
	eor #$FE
	sta vx+6,x
@7:	dex
	bpl @4
	lda step
	and #7
	tax
	lda ax,x
	jsr sum
	lda gl,x
	jsr sum
	lda vx,x
	jmp sum
frm:	.byte 4,28,52,76
jump:	.byte 1,2,4,4,4,4,2,1
	.include "t2.inc"
	.include "end.inc"
