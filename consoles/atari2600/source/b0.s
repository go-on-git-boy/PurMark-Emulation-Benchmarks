; bank 0: the title, FLIGHT and the page with the results
	.include "com.inc"
	.zeropage
	.org own
S=7			; strips of the sky, two sorts of saucers in each
N=2*S
ax:	.res N
vx:	.res N
ay:	.res N			; how far down in its strip, 0 to 11
vy:	.res N
gl:	.res N			; low part of the picture's place
hit:	.res S
pos:	.res 1
shx:	.res 1
shy:	.res 1
bi:	.res 1
p0:	.res 2
p1:	.res 2
	.org own
pt:	.res 12
buf=own+12			; 30 bytes for the check number, only on the result page
ln=buf+30
pg=buf+31
pa=buf+32
cnt=buf+34
	.code
	.org comend
main:	lda phase
	beq title
	jmp result
title:	lda #0
	sta pg
	sta tick
@1:	jsr page
	lda tick
	cmp #240
	bne @1
; ---- FLIGHT
	ldx #0			; empty memory from own on
	txa
@2:	sta own,x
	inx
	cpx #85
	bne @2
	sta late
	sta tick
	sta prog
	sta ch
	sta ch+1
	sta ck
	sta ck+1
	sta step
	sta step+1
	lda #1
	sta rs
	sta rs+1
	ldx #N-1
@3:	jsr rnd
	and #127
	clc
	adc #16
	sta ax,x
	jsr rnd
	and #1
	clc
	adc #1			; never 0: it would go on upwards for ever
	sta ay,x
	and #1
	tay
	lda pm,y
	sta vy,x
	jsr rnd
	and #1
	tay
	lda pm,y
	sta vx,x
	dex
	bpl @3
	lda #60
	sta shx
	lda #12
	sta shy
frame:	jsr top
	jsr sim
	jsr light
	jsr head
	lda #$9A
	sta WSYNC
	sta COLUBK
	lda #0
	sta bi
strip:	ldx bi
	sta WSYNC
	lda gl,x
	sta p0
	lda gl+S,x
	sta p1
	lda #>ufo
	sta p0+1
	sta p1+1
	lda nz0,x
	sta NUSIZ0
	lda nz1,x
	sta NUSIZ1
	lda hit,x
	beq @1
	lda #$1E
	bne @2
@1:	lda co0,x
@2:	sta COLUP0
	lda co1,x
	sta COLUP1
	lda ax,x
	setx 0
	ldx bi
	lda ax+S,x
	setx 1
	ldy #12
	sta WSYNC
	sta HMOVE
@3:	sta WSYNC
	lda (p0),y
	sta GRP0
	lda (p1),y
	sta GRP1
	dey
	bpl @3
	sta WSYNC
	inc bi
	lda bi
	cmp #S
	bne strip
; the land
	lda shx
	setx 0
	lda shx
	clc
	adc #16
	setx 1
	lda #$C4
	ldy #2
	sta WSYNC
	sta HMOVE
	sty NUSIZ0
	ldy #0
	sty NUSIZ1
	sty t1
	ldy #$0E
	sty COLUP0
	ldy #$1E
	sty COLUP1
	tax
	ldy #44
@4:	sta WSYNC
	stx COLUBK
	lda t1
	sta GRP0
	sta GRP1
	tya
	sec
	sbc shy
	cmp #22
	bcs @5
	tax
	lda ship,x
	bcc @6
@5:	lda #0
@6:	sta t1
	lda landz,y
	clc
	adc pos
	and #16
	tax
	lda lcol,x
	tax
	dey
	bpl @4
	lda #0
	sta WSYNC
	sta COLUBK
	sta GRP0
	sta GRP1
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
	inc phase
	ldx #1
	jmp goto
@8:	jmp frame
pm:	.byte 1,$FF
nz0:	.byte 3,6,3,6,3,6,3	; three of each sort, near together or further apart: more the chip can't do
nz1:	.byte 6,3,6,3,6,3,6
co0:	.byte $36,$56,$26,$76,$46,$5C,$32
co1:	.byte $0C,$C8,$0E,$48,$DA,$0A,$CC
lcol:	.byte $C4
	.res 15
	.byte $C8
; one step: ships bounce off the edges and off each other
sim:	dec pos
	dec pos
	ldx #N-1
@1:	lda ax,x
	clc
	adc vx,x
	sta ax,x
	cmp #130
	bcc @2
	lda #$FF
	bne @3
@2:	cmp #6
	bcs @4
	lda #1
@3:	sta vx,x
@4:	txa
	eor step
	and #3
	bne @7
	lda ay,x
	clc
	adc vy,x
	sta ay,x
	beq @5
	cmp #3
	bcc @7
	lda #$FF
	bne @6
@5:	lda #1
@6:	sta vy,x
@7:	lda #11			; its lowest line is always empty: that is what stays on the screen below
	sec
	sbc ay,x
	sta gl,x
	dex
	bpl @1
	ldx #S-1
@8:	lda hit,x
	beq @9
	dec hit,x
	jmp @11
@9:	lda ax,x
	sec
	sbc ax+S,x
	clc
	adc #10
	cmp #20
	bcs @11
	lda #20
	sta hit,x
	jsr rnd
	and #1
	tay
	lda pm,y
	sta vx,x
	eor #$FE
	sta vx+S,x
@11:	dex
	bpl @8
	lda step		; the own ships go to and fro
	and #64
	beq @12
	dec shx
	dec shx
@12:	inc shx
	lda step
	and #31
	cmp #16
	bcc @13
	eor #31
@13:	clc
	adc #8
	sta shy
	lda step
	and #7
	tax
	lda ax,x
	jsr sum
	lda ay,x
	jsr sum
	lda gl,x
	jmp sum
; ---- pages: 11 lines of 12 letters
result:	lda #11
	sta pg
	ldx #0			; the check number as letters: two signs a column
@1:	stx cnt
	txa
	lsr
	lsr
	lsr
	tax
	lda ch,x		; ch, ck: low byte first, shown as it is stored
	pha
	lsr
	lsr
	lsr
	lsr
	jsr five
	tax
	ldy cnt
	jsr back
	lda #5
	sta t0
@2:	lda hexrow,x
	asl
	asl
	asl
	asl
	sta buf,y
	inx
	iny
	dec t0
	bne @2
	pla
	and #15
	jsr five
	tax
	ldy cnt
	jsr back
	lda #5
	sta t0
@3:	lda hexrow,x
	ora buf,y
	sta buf,y
	inx
	iny
	dec t0
	bne @3
	lda cnt
	clc
	adc #8
	tax
	cpx #32
	bne @1
	lda #0
	ldy #9
@4:	sta buf+20,y
	dey
	bpl @4
	lda ch
	cmp #<(EXPECT>>24)
	bne @5
	lda ch+1
	cmp #<(EXPECT>>16)
	bne @5
	lda ck
	cmp #<(EXPECT>>8)
	bne @5
	lda ck+1
	cmp #<EXPECT
	bne @5
	lda #<T_RIGHT
	ldy #>T_RIGHT
	jmp @6
@5:	lda #<T_WRONG
	ldy #>T_WRONG
@6:	ldx late
	beq @7
	lda #<T_LATE
	ldy #>T_LATE
@7:	sta t2
	sty t3
@8:	jsr page
	jmp @8
five:	sta t0
	asl
	asl
	adc t0
	rts
back:	lda cnt			; cnt/8*5
	lsr
	lsr
	lsr
	sta t0
	asl
	asl
	adc t0
	tay
	rts
; one picture of a page. On the result page line 11 is "right" or "wrong", with the number above it
page:	sync			; no tune here: the pages are silent
	lda #0
	sta AUDV0
	sta AUDV1
	sta COLUBK
	sta PF0
	sta PF1
	sta PF2
	jsr light
	lda #3
	sta NUSIZ0
	sta NUSIZ1
	sta VDELP0
	sta VDELP1
	lda #0
	sta REFP0
	sta REFP1
	lda #53
	setx 0
	lda #61
	setx 1
	sta WSYNC
	sta HMOVE
	ldx pg
	lda #11
	sta ln
@1:	sta WSYNC
	stx cnt
	lda pglo,x
	sta pa
	lda pghi,x
	sta pa+1
	cpx #21			; the last line of the result page is found out when it runs
	bne @2
	lda t2
	sta pa
	lda t3
	sta pa+1
@2:	lda pa
	sta WSYNC
	ldx #0
	clc
@3:	sta pt,x
	inx
	inx
	adc #5
	cpx #12
	bne @3
	sta WSYNC
	lda pa+1
	sta pt+1
	sta pt+3
	sta pt+5
	sta pt+7
	sta pt+9
	sta pt+11
	ldx ln
	lda pcol,x
	sta COLUP0
	sta COLUP1
	sta WSYNC
	sta WSYNC
	sta WSYNC
.macro sixp
	lda (pt),y
	sta GRP0
	sta WSYNC
	lda (pt+2),y
	sta GRP1
	lda (pt+4),y
	sta GRP0
	lda (pt+6),y
	sta t1
	lda (pt+8),y
	tax
	lda (pt+10),y
	tay
	lda t1
	sta GRP1
	stx GRP0
	sty GRP1
	sta GRP0
.endmacro
	ldy #4
	sty cnt
@6:	sixp
	ldy cnt
	sixp
	dec cnt
	ldy cnt
	bpl @6
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	ldx pg
	inc pg
	inx
	dec ln
	beq @7
	jmp @1
@7:	ldy #0
@8:	sta WSYNC
	iny
	cpy #FILL
	bne @8
	lda pg
	sec
	sbc #11
	sta pg
	jsr dark
	jmp dend
FILL=13
pcol:	.byte $0E,$0E,$0E,$0E,$0E,$0E,$0E,$0E,$0E,$0E,$1E,$1E
	.include "t0.inc"
	.include "end.inc"
