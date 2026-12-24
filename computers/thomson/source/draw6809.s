; draw6809.s : the quick parts for a picture with a bit for each point, lines of 32 bytes one after the other, from _buf on
	PRAGMA nolist
	SECTION vars,constant
_gc	EQU $2100
_gx0	EQU $2101
_gx1	EQU $2102
_gy	EQU $2103
_gy1	EQU $2104
_gstrip	EQU $2105
v	EQU $2106
m	EQU $2107
u	EQU $2108
n	EQU $2109
dx	EQU $210A
dy	EQU $210B
err	EQU $210C
dirn	EQU $210D		; two bytes
k	EQU $210F
wd	EQU $2110
ht	EQU $2111
col	EQU $2112
c1	EQU $2113
line	EQU $2114		; two bytes
w1	EQU $2116
	EXPORT _gc
	EXPORT _gx0
	EXPORT _gx1
	EXPORT _gy
	EXPORT _gy1
	EXPORT _gstrip
	ENDSECTION
PH	EQU 160
	EXPORT _row
	EXPORT _span
	EXPORT _strip_
	EXPORT _line_
	EXPORT _spr
	EXPORT _clear_to
	EXPORT _pixels
	EXPORT _mulu
	EXPORT _mul8
	EXPORT _scale
	EXPORT _copy_out
	IMPORT _buf
	IMPORT _spr_data
	IMPORT _spr_off
	IMPORT _spr_w
	IMPORT _spr_h
	SECTION code

pat0	FCB 0,255,$88,$AA,$77,255,$F0,$80

pat1	FCB 0,255,$22,$55,$DD,0,$0F,$08

bits	FCB $80,$40,$20,$10,8,4,2,1

left	FCB $ff,$7f,$3f,$1f,$0f,7,3,1

right	FCB $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
; X = line gy, A = the pattern of gc there

where	LDB <_gy
	LDA #32
	MUL
	ADDD #_buf
	TFR D,X
	LDB <_gc
	LDA <_gy
	LSRA
	BCS w@
	PSHS X
	LDX #pat0
	LDA B,X
	PULS X,PC
w@	PSHS X
	LDX #pat1
	LDA B,X
	PULS X,PC

_row	PSHS U,Y
	LBSR where
	LEAU 32,X
	TFR A,B
	TFR D,X
	TFR D,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D
	PULS U,Y,PC

_span	PSHS U
	LBSR where
	STA <v
	LDB <_gx0
	LSRB
	LSRB
	LSRB
	STB <n
	ABX
	LDB <_gx1
	LSRB
	LSRB
	LSRB
	SUBB <n
	STB <n			; bytes to go after the first
	LDB <_gx0
	ANDB #7
	LDU #left
	LDA B,U
	STA <m
	LDB <_gx1
	ANDB #7
	LDU #right
	LDA B,U
	STA <u
	LDB <n
	BNE far@
	ANDA <m
	STA <u
	BRA last@
far@	LDA ,X
	EORA <v
	ANDA <m
	EORA ,X
	STA ,X+
	DECB
	BEQ last@
	LDA <v
l@	STA ,X+
	DECB
	BNE l@
last@	LDA ,X
	EORA <v
	ANDA <u
	EORA ,X
	STA ,X
	PULS U,PC
; lines gy to gy1 of a strip a byte wide

_strip_	LDB <_gy1
	CMPB #255
	BEQ r@
	SUBB <_gy
	BCS r@
	INCB
	STB <n
	LBSR where
	STA <v
	LDB <_gstrip
	ABX
	LDB <_gc			; the other pattern
	PSHS X
	LDA <_gy
	LSRA
	BCS o@
	LDX #pat1
	BRA p@
o@	LDX #pat0
p@	LDB B,X
	PULS X
	LDA <v
e@	PSHS B
	LDB <n
	SUBB #8
	BCS s@
	STB <n
	PULS B
	STA ,X
	STB 32,X
	STA 64,X
	STB 96,X
	LEAX 128,X
	STA ,X
	STB 32,X
	STA 64,X
	STB 96,X
	LEAX 128,X
	BRA e@
s@	PULS B
	LSR <n
	BCC t@
	STA ,X			; an odd number: one, then the two change places
	LEAX 32,X
	EXG A,B
t@	TST <n
	BEQ r@
q@	STA ,X
	STB 32,X
	LEAX 64,X
	DEC <n
	BNE q@
r@	RTS
; white points from gx0,gy to gx1,gy1

_line_	LDA <_gx1
	CMPA <_gx0
	BHS a@
	LDB <_gx0
	STA <_gx0
	STB <_gx1
	LDA <_gy
	LDB <_gy1
	STA <_gy1
	STB <_gy
a@	LDA <_gx1
	SUBA <_gx0
	STA <dx
	LDX #32
	LDA <_gy1
	SUBA <_gy
	BHS b@
	NEGA
	LDX #-32
b@	STA <dy
	STX <dirn
	LDB <_gy
	LDA #32
	MUL
	ADDD #_buf
	TFR D,X
	LDB <_gx0
	LSRB
	LSRB
	LSRB
	ABX
	PSHS U
	LDU #bits
	LDB <_gx0
	ANDB #7
	LDB B,U
	STB <m
	LDU <dirn
	STU <line
	TFR U,D			; U = way to the next line
	LDA <dy
	CMPA <dx
	BHS steep
	LDA <dx
	INCA
	STA <n
	LDA <dx
	LSRA
	STA <err
	LDB <m
l@	PSHS B
	ORB ,X
	STB ,X
	PULS B
	LSRB
	BCC c@
	RORB
	LEAX 1,X
c@	LDA <err
	SUBA <dy
	BHS x@
	ADDA <dx
	STA <err
	EXG D,U
	LEAX D,X
	EXG D,U
	DEC <n
	BNE l@
	PULS U,PC
x@	STA <err
	DEC <n
	BNE l@
	PULS U,PC

steep	LDA <dy
	INCA
	STA <n
	LDA <dy
	LSRA
	STA <err
	LDB <m
l@	PSHS B
	ORB ,X
	STB ,X
	EXG D,U
	LEAX D,X
	EXG D,U
	PULS B
	LDA <err
	SUBA <dx
	BHS x@
	ADDA <dy
	STA <err
	LSRB
	BCC y@
	RORB
	LEAX 1,X
y@	DEC <n
	BNE l@
	PULS U,PC
x@	STA <err
	DEC <n
	BNE l@
	PULS U,PC
; void spr(u8 id,s16 x,s16 y): bytes of mask (set: stays) and picture in turn

_spr	LDB 3,S
	LDX #_spr_w
	ABX
	LDA ,X
	ADDA #7
	LSRA
	LSRA
	LSRA
	STA <wd
	LDX #_spr_h
	ABX
	LDA ,X
	STA <ht
	LDX #_spr_off
	ABX
	ABX
	LDD ,X
	ADDD #_spr_data
	TFR D,X			; the picture
	LDD 4,S			; which byte
	ANDB #7
	STB <c1
	LDD 4,S
	ASRA
	RORB
	ASRA
	RORB
	ASRA
	RORB
	STB <col
	TSTA
	BEQ i@
	CMPA #255
	BNE no@
	TSTB
	BPL no@
	BRA y@
i@	CMPB #32
	BHS no@
y@	LDD 6,S
	TSTA
	BEQ down@
	CMPA #255
	BNE no@
	ADDB <ht			; begins above the picture
	BCC no@
	BEQ no@
	LDA <ht
	STB <ht
	SUBA <ht			; lines left out
	LDB <wd
	LSLB
	MUL
	LEAX D,X
	CLRB
	BRA on@
no@	RTS
down@	CMPB #PH
	BHS no@
	PSHS B
	LDB #PH
	SUBB ,S+
	CMPB <ht
	BHS v@
	STB <ht
v@	LDB 7,S
on@	PSHS U,Y
	LDA #32
	MUL
	ADDD #_buf
	STD <line
	TFR X,U			; U = picture
	LDB <col
	SEX
	ADDD <line
	TFR D,X			; X = where
	STX <line
	LDB #1			; 256 >> shift
	LDA <c1
	BEQ g@
	STB <k
	LDB #8
	SUBB <c1
s@	LSL <k
	DECB
	BNE s@
g@	LDA <col
	BMI slow
	ADDA <wd
	CMPA #31
	BHI slow
	LDA <c1
	LBEQ flat
; all of it inside, between bytes
l@	LDA <wd
	STA <n
b@	LDA ,U+
	COMA
	BEQ e@
	LDB <k
	MUL
	COMA
	COMB
	ANDA ,X
	ANDB 1,X
	STD ,X
	LDA ,U+
	LDB <k
	MUL
	ORA ,X
	ORB 1,X
	STD ,X+
	DEC <n
	BNE b@
	BRA f@
e@	LEAU 1,U
	LEAX 1,X
	DEC <n
	BNE b@
f@	LDX <line
	LEAX 32,X
	STX <line
	DEC <ht
	BNE l@
	PULS U,Y,PC
; over an edge: each byte is asked

slow	LDA <wd
	STA <n
	LDA <col
	STA <w1
b@	LDA ,U+
	COMA
	LDB <c1
	BEQ z@
	LDB <k
	MUL
z@	COMA
	COMB
	TFR D,Y			; masks
	LDA ,U+
	LDB <c1
	BEQ y@
	LDB <k
	MUL
y@	STD <v			; v, m = what comes
	TFR Y,D
	STB <u
	LDB <w1
	CMPB #32
	BHS h@
	ANDA ,X
	ORA <v
	STA ,X
h@	LEAX 1,X
	INC <w1
	LDB <c1
	BEQ j@
	LDB <w1
	CMPB #32
	BHS j@
	LDA <u
	ANDA ,X
	ORA <m
	STA ,X
j@	DEC <n
	BNE b@
	LDX <line
	LEAX 32,X
	STX <line
	DEC <ht
	BNE slow
	PULS U,Y,PC
; no shift

flat	LDB <wd
b@	LDA ,U+
	ANDA ,X
	ORA ,U+
	STA ,X+
	DECB
	BNE b@
	LDX <line
	LEAX 32,X
	STX <line
	DEC <ht
	BNE flat
	PULS U,Y,PC
; void clear_to(u8 lines)

_clear_to LDB 3,S
	BEQ r@
	PSHS U,Y
	STB <n
	LDA #32
	MUL
	ADDD #_buf
	TFR D,U
	LDD #0
	TFR D,X
	TFR D,Y
l@	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D,X,Y
	PSHU D
	DEC <n
	BNE l@
	PULS U,Y,PC
r@	RTS
; u16 pixels(void): h = (h turned to the left) + byte

_pixels	LDX #_buf
	LDD #0
l@	LSLB
	ROLA
	ADCB #0
	ADDB ,X+
	ADCA #0
	CMPX #_buf+PH*32
	BNE l@
	RTS

_mulu	LDA 3,S
	LDB 5,S
	MUL
	RTS

_mul8	LDA 3,S
	LDB 5,S
	MUL
	TST 3,S
	BPL a@
	SUBA 5,S
a@	TST 5,S
	BPL b@
	SUBA 3,S
b@	RTS
; u16 scale(u16 w,u8 b): w * b / 256

_scale	LDA 3,S
	LDB 5,S
	MUL
	STA <u
	LDA 2,S
	LDB 5,S
	MUL
	ADDB <u
	ADCA #0
	RTS
; the picture to the screen: 172 lines of 32 of its 40 bytes, from line 14 on

_copy_out PSHS U,Y
	LDU #_buf
	LDY #14*40+4+16
	LDA #172
	STA <n
l@	PULU D,X
	STD -16,Y
	STX -14,Y
	PULU D,X
	STD -12,Y
	STX -10,Y
	PULU D,X
	STD -8,Y
	STX -6,Y
	PULU D,X
	STD -4,Y
	STX -2,Y
	PULU D,X
	STD ,Y
	STX 2,Y
	PULU D,X
	STD 4,Y
	STX 6,Y
	PULU D,X
	STD 8,Y
	STX 10,Y
	PULU D,X
	STD 12,Y
	STX 14,Y
	LEAY 40,Y
	DEC <n
	BNE l@
	PULS U,Y,PC
	ENDSECTION
