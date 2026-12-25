; com.inc : names of the chips, the memory that all parts share, macros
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
RESMP0=$28
RESMP1=$29
HMOVE=$2A
HMCLR=$2B
BANK=$3F		; the number written here shows up at F000 to F7FF
P0=0			; objects for pos
P1=1
M0=2
M1=3
BL=4
OFS=40		; what pos adds: a+OFS stands at a
	.zeropage
	.org $80
ch:	.res 2		; the check number
ck:	.res 2
rs:	.res 2		; random numbers
step:	.res 2		; which picture of the part
tk:	.res 1		; which of the 35 dark double lines
sb:	.res 1		; the bank with this picture's sound and the drawing code
lb:	.res 1		; the bank with the sums of this part
nib:	.res 1		; $40: the sound is in the upper half of each byte
sp:	.res 2		; this picture's sound, lit lines
tp:	.res 2		; and dark lines
nsb:	.res 1		; the same for the next picture
nsp:	.res 2
ntp:	.res 2
kv:	.res 2		; where its drawing code starts
nnib:	.res 1
phase:	.res 1
new:	.res 1
barc:	.res 1
bar:	.res 2		; the bar at the top right, 8 and 4 bits
t0:	.res 1
t1:	.res 1
t2:	.res 1
t3:	.res 1
own:			; from here every part has its own; the stack grows down from FF
	.code
.macro W		; to the next line. Between two ticks there is exactly one
	sta WSYNC
.endmacro
.macro T
	jsr tick
.endmacro
; the sound of a double line. Flag V says which half of the byte: "bit nib" sets it, adc and sbc destroy it
.macro SND		; always 19 cycles
	.local h,s
	lda (sp),y
	bvs h
	nop
	nop
	nop
	bvc s
h:	lsr
	lsr
	lsr
	lsr
s:	sta AUDV0
.endmacro
.macro SNDV		; 11 or 18 cycles
	.local s
	lda (sp),y
	bvc s
	lsr
	lsr
	lsr
	lsr
s:	sta AUDV0
.endmacro
.macro HM		; next line, everything that has to move moves
	sta WSYNC
	sta HMOVE
.endmacro
.macro SL n		; waits n cycles, not 1
	.if (n) .mod 2
	sta $2D		; nothing there; bit would change V
	.repeat ((n)-3)/2
	nop
	.endrepeat
	.else
	.repeat (n)/2
	nop
	.endrepeat
	.endif
.endmacro
; the table stays inside one page
.macro PAGE n
	.if (* .mod 256)+(n)>256
	.res 256-(* .mod 256),0
	.endif
.endmacro
