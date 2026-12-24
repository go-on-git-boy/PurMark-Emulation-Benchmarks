; what every bank has: names of the chips, start, the change of banks, the parts of a picture, sound, random numbers, check number
	.setcpu "6502"
VSYNC=$00
VBLANK=$01
WSYNC=$02
NUSIZ0=$04
NUSIZ1=$05
COLUP0=$06
COLUP1=$07
COLUPF=$08
COLUBK=$09
CTRLPF=$0A
REFP0=$0B
REFP1=$0C
PF0=$0D
PF1=$0E
PF2=$0F
RESP0=$10
RESP1=$11
RESM0=$12
RESM1=$13
RESBL=$14
AUDC0=$15
AUDC1=$16
AUDF0=$17
AUDF1=$18
AUDV0=$19
AUDV1=$1A
GRP0=$1B
GRP1=$1C
ENAM0=$1D
ENAM1=$1E
ENABL=$1F
HMP0=$20
HMP1=$21
HMM0=$22
HMM1=$23
HMBL=$24
VDELP0=$25
VDELP1=$26
HMOVE=$2A
HMCLR=$2B
INTIM=$284
TIM64T=$296
	.zeropage
	.org $80
ch:	.res 2		; the check number
ck:	.res 2
rs:	.res 2		; random numbers
step:	.res 2
tick:	.res 1
late:	.res 1		; a picture's sums did not fit into its time
prog:	.res 1
phase:	.res 1		; which scene comes next
t0:	.res 1
t1:	.res 1
t2:	.res 1
t3:	.res 1
own:			; from here every scene has its own
	.code
	.org $F000
	jmp main
.macro ali n
	.res (n-(* .mod n)) .mod n,0
.endmacro
; places object o at a (0 to 159), used up the line
.macro setx o
	.local w,v
	.if (* .mod 256)>240		; the loop must not lie over the end of a page: that costs time
	jmp v
	ali 256
	.endif
v:
	sta WSYNC
	sec
	nop
w:	sbc #15
	bcs w
	eor #7
	asl
	asl
	asl
	asl
	sta HMP0+o
	sta RESP0+o
.endmacro
; the start of a picture: the beam goes up, then 37 dark lines with time for sums
.macro sync
	lda #2
	sta WSYNC
	sta VSYNC
	inc tick
	sta WSYNC
	sta WSYNC
	lda #0
	sta WSYNC
	sta VSYNC
	lda #43
	sta TIM64T
.endmacro
top:	sync
	lda tick
	lsr
	lsr
	lsr
	and #31
	tax
	lda tunec,x
	sta AUDC0
	lda tunef,x
	sta AUDF0
	lda #5
	sta AUDV0
	txa
	and #1
	beq @1
	lda #8			; a hiss
	sta AUDC1
	lda #2
	sta AUDF1
	lda tick
	and #4
	lsr
	eor #2
	sta AUDV1
	rts
@1:	txa
	lsr
	lsr
	tax
	lda #6
	sta AUDC1
	lda bassf,x
	sta AUDF1
	lda #6
	sta AUDV1
	rts
; waits until the dark lines are over
light:	lda INTIM
	bmi @2
@1:	lda INTIM
	bne @1
	sta WSYNC
	sta VBLANK
	rts
@2:	lda #1
	sta late
	lda #0
	sta WSYNC
	sta VBLANK
	rts
; after the last line: 30 dark lines
dark:	lda #2
	sta WSYNC
	sta VBLANK
	lda #34
	sta TIM64T
	rts
dend:	lda INTIM
	bmi @2
@1:	lda INTIM
	bne @1
	rts
@2:	lda #1
	sta late
	rts
rnd:	ldy #8			; a shift register of 16 bits, 8 steps
	lda rs
@1:	asl
	rol rs+1
	bcc @2
	eor #$2D
@2:	dey
	bne @1
	sta rs
	rts
; a goes into the check number
sum:	eor ch
	asl
	rol ch+1
	adc #0
	sta ch
	clc
	adc ck
	sta ck
	lda ck+1
	rol
	eor ch+1
	sta ck+1
	rts
; the 24 lines above a scene: name and bar
head:	lda #0
	sta COLUBK
	sta GRP0
	sta GRP1
	sta REFP0
	sta REFP1
	sta PF0
	sta PF1
	sta PF2
	lda #$0E
	sta COLUP0
	sta COLUP1
	lda #3
	sta NUSIZ0
	sta NUSIZ1
	sta VDELP0
	sta VDELP1
	lda #53
	setx 0
	lda #61
	setx 1
	sta WSYNC
	sta HMOVE
	lda #1
	sta CTRLPF
.macro six
	lda name,y
	sta GRP0
	sta WSYNC
	lda name+5,y
	sta GRP1
	lda name+10,y
	sta GRP0
	lda name+15,y
	sta t1
	lda name+20,y
	tax
	lda name+25,y
	tay
	lda a:t1
	nop
	nop
	sta GRP1
	stx GRP0
	sty GRP1
	sta GRP0
.endmacro
	ldy #4
	sty t0
@1:	six
	ldy t0
	six
	dec t0
	ldy t0
	bpl @1
	lda #0
	sta GRP0
	sta GRP1
	sta GRP0
	sta VDELP0
	sta VDELP1
	sta CTRLPF
	sta WSYNC
	sta HMCLR
	lda #$46
	sta COLUPF
	ldx prog
	ldy #3
@2:	sta WSYNC
	lda bar0,x
	sta PF0
	lda bar1,x
	sta PF1
	lda bar2,x
	sta PF2
	nop
	nop
	nop
	lda #0
	sta PF0
	nop
	nop
	sta PF1
	nop
	nop
	nop
	sta PF2
	dey
	bne @2
	sta WSYNC
	sta PF0
	sta PF1
	sta PF2
	rts
; the bar: one more every 32 pictures
.macro barstep
	.local n
	lda tick
	and #31
	bne n
	lda prog
	cmp #20
	bcs n
	inc prog
n:
.endmacro
comend:
