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
	EXPORT _shifts
	IMPORT _mens
	IMPORT _buf
	IMPORT _spr_data
	IMPORT _spr_off
	IMPORT _spr_w
	IMPORT _spr_h
	SECTION code

pat0	FCB 0,255,$88,$AA,$77,255,$F0,$80

pat1	FCB 0,255,$22,$55,$DD,0,$0F,$08


left	FCB $ff,$7f,$3f,$1f,$0f,7,3,1

right	FCB $80,$c0,$e0,$f0,$f8,$fc,$fe,$ff
; X = line gy, A = the pattern of gc there. Uses U

where	LDA #32
	LDB <_gy
	MUL
	ADDD #_buf
	TFR D,X
	LDU #pat0
	LDA <_gy
	LSRA
	BCC w@
	LDU #pat1
w@	LDB <_gc
	LDA B,U
	RTS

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
	LSLB			; into the middle of a row of instructions, one for each byte
	NEGB
	LDU #filled
	LDA <v
	JMP B,U
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
	STA ,X+
filled	EQU *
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
	PSHS U
	LBSR where
	STA <v
	LDB <_gstrip
	ABX
	LDB <_gc			; the other pattern
	LDA <_gy
	LSRA
	LDU #pat1
	BCC p@
	LDU #pat0
p@	LDA B,U
	STA <m
	LDB <n			; into the middle of a row of instructions, one for each line, eight of them to a block of 28 bytes
	LSRB
	LSRB
	LSRB
	LDA #28
	MUL
	STD <line
	LDU #striped
	LDB <n
	ANDB #7
	BEQ e@
	LSLB
	LDU #short
	LDU B,U
	LSLB			; X = the middle of the block: 32 times the lines, less 128
	LSLB
	LSLB
	ABX
	ABX
	LEAX -128,X
	BRA f@
e@	LEAX 128,X
f@	TFR U,D
	SUBD <line
	TFR D,U
	PSHS U
	LDB <m
	LDA <n
	LSRA
	LDA <v
	BCC g@
	EXG A,B
g@	RTS				; goes to the address on the stack
r@	RTS
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
	STA <-128,X
	STB <-96,X
	STA <-64,X
	STB <-32,X
	STA <0,X
	STB <32,X
	STA <64,X
	STB <96,X
	LEAX 256,X
striped	PULS U,PC
short	FDB striped,striped-7,striped-10,striped-13,striped-16,striped-19,striped-22,striped-25
; white points from gx0,gy to gx1,gy1. Eight copies, one for each bit, going down and going up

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
a@	PSHS U,Y
	LDA <_gx1
	SUBA <_gx0
	STA <dx
	LDU #down
	LDA <_gy1
	SUBA <_gy
	BHS b@
	NEGA
	LDU #up
b@	STA <dy
	LDA #32
	LDB <_gy
	MUL
	ADDD #_buf
	TFR D,X
	LDB <_gx0
	LSRB
	LSRB
	LSRB
	ABX
	LDB <_gx0
	ANDB #7
	LSLB
	LEAU B,U
	LDA <dy
	CMPA <dx
	BHS c@
	LDB <dx			; more to the side than down: Y points, A = what is left until the next line, B = points for this byte
	CLRA
	TFR D,Y
	LEAY 1,Y
	LDA <dx
	LSRA
	CLRB
	JMP [,U]
c@	CLRA
	LDB <dy
	TFR D,Y
	LEAY 1,Y
	LDA <dy
	LSRA
	JMP [16,U]
down	FDB ds0,ds1,ds2,ds3,ds4,ds5,ds6,ds7
	FDB dt0,dt1,dt2,dt3,dt4,dt5,dt6,dt7
ds0	ORB #128
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn0
ds1	ORB #64
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn1
ds2	ORB #32
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn2
ds3	ORB #16
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn3
ds4	ORB #8
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn4
ds5	ORB #4
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn5
ds6	ORB #2
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn6
ds7	ORB #1
	LEAY -1,Y
	BEQ dend
	SUBA <dy
	BCS dn7
	ORB ,X
	STB ,X+
	CLRB
	BRA ds0
dend	ORB ,X
	STB ,X
	PULS U,Y,PC
dn0	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds1
dn1	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds2
dn2	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds3
dn3	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds4
dn4	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds5
dn5	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds6
dn6	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 32,X
	CLRB
	BRA ds7
dn7	ADDA <dx
	ORB ,X
	STB ,X
	LEAX 33,X
	CLRB
	LBRA ds0
dt0	LDB #128
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt0
	ADDA <dy
dt1	LDB #64
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt1
	ADDA <dy
dt2	LDB #32
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt2
	ADDA <dy
dt3	LDB #16
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt3
	ADDA <dy
	BRA dt4
dout	PULS U,Y,PC
dt4	LDB #8
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt4
	ADDA <dy
dt5	LDB #4
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt5
	ADDA <dy
dt6	LDB #2
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt6
	ADDA <dy
dt7	LDB #1
	ORB ,X
	STB ,X
	LEAX 32,X
	LEAY -1,Y
	BEQ dout
	SUBA <dx
	BCC dt7
	ADDA <dy
	LEAX 1,X
	LBRA dt0
up	FDB us0,us1,us2,us3,us4,us5,us6,us7
	FDB ut0,ut1,ut2,ut3,ut4,ut5,ut6,ut7
us0	ORB #128
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un0
us1	ORB #64
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un1
us2	ORB #32
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un2
us3	ORB #16
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un3
us4	ORB #8
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un4
us5	ORB #4
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un5
us6	ORB #2
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un6
us7	ORB #1
	LEAY -1,Y
	BEQ uend
	SUBA <dy
	BCS un7
	ORB ,X
	STB ,X+
	CLRB
	BRA us0
uend	ORB ,X
	STB ,X
	PULS U,Y,PC
un0	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us1
un1	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us2
un2	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us3
un3	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us4
un4	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us5
un5	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us6
un6	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -32,X
	CLRB
	BRA us7
un7	ADDA <dx
	ORB ,X
	STB ,X
	LEAX -31,X
	CLRB
	LBRA us0
ut0	LDB #128
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut0
	ADDA <dy
ut1	LDB #64
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut1
	ADDA <dy
ut2	LDB #32
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut2
	ADDA <dy
ut3	LDB #16
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut3
	ADDA <dy
	BRA ut4
uout	PULS U,Y,PC
ut4	LDB #8
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut4
	ADDA <dy
ut5	LDB #4
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut5
	ADDA <dy
ut6	LDB #2
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut6
	ADDA <dy
ut7	LDB #1
	ORB ,X
	STB ,X
	LEAX -32,X
	LEAY -1,Y
	BEQ uout
	SUBA <dx
	BCC ut7
	ADDA <dy
	LEAX 1,X
	LBRA ut0
; the figures are there in all eight places of a byte, made by _shifts: two bytes of mask, two of picture, one and one
; X = _mens + (id * 8 + place) * 120

man	LDB 5,S
	LSRB
	LSRB
	LSRB
	STB <col
	LDA #32
	LDB 7,S
	MUL
	ADDD #_buf
	TFR D,X
	LDB <col
	ABX
	LDA 3,S
	LSLA
	LSLA
	LSLA
	STA <v
	LDA 5,S
	ANDA #7
	ORA <v
	LDB #120
	MUL
	ADDD #_mens
	PSHS U
	TFR D,U
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULU D
	ANDA ,X
	ANDB 1,X
	ADDD ,U++
	STD ,X
	LDA 2,X
	ANDA ,U+
	ORA ,U+
	STA 2,X
	LEAX 32,X
	PULS U,PC
; void shifts(void)

_shifts	PSHS U,Y
	LDY #_mens
	CLR <k			; which figure
a@	LDA #1
	STA <v			; 256 >> place, 0 for none
	CLR <c1
b@	LDB <k
	LDX #_spr_off
	ABX
	ABX
	LDD ,X
	ADDD #_spr_data
	TFR D,U
	LDA #20
	STA <n
c@	LDA ,U			; mask of the first byte
	BSR two
	STD ,Y
	LDA 2,U
	BSR two
	ORA 1,Y
	STD <dirn
	LDA ,Y
	LDB <dirn
	COMA
	COMB
	STD ,Y
	LDB <dirn+1
	COMB
	STB 4,Y
	LDA 1,U
	BSR pic
	STD 2,Y
	LDA 3,U
	BSR pic
	ORA 3,Y
	STA 3,Y
	STB 5,Y
	LEAU 4,U
	LEAY 6,Y
	DEC <n
	BNE c@
	INC <c1
	LDA <c1
	CMPA #8
	BNE b@
	INC <k
	LDA <k
	CMPA #8
	BNE a@
	PULS U,Y,PC
; A moved right by c1 places into D

two	COMA
pic	CLRB
	PSHS A
	LDA <c1
	STA <u
	PULS A
t@	TST <u
	BEQ r@
	LSRA
	RORB
	DEC <u
	BRA t@
r@	RTS
; void spr(u8 id,s16 x,s16 y): bytes of mask (set: stays) and picture in turn

_spr	LDB 3,S
	CMPB #8
	BHS o@
	LDD 6,S
	TSTA
	BNE o@
	CMPB #PH-20
	BHI o@
	LDD 4,S
	TSTA
	BNE o@
	CMPB #30*8
	LBLO man
o@	LDB 3,S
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
