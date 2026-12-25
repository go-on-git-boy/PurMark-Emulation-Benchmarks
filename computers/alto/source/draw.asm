; draw.asm : the drawing of the game by hand, Xerox Alto II. Eight blocks in one word, the leftmost is 128
; a word with some bits put on: AC0 = value, AC1 = mask, AC3 is used
f.rect_:	STA 3,back3
	LDA 2,=128
	LDA 0,v.rx1
	SUBZ# 2,0,SZC
	JMP rout
	LDA 1,=63
	SUBZ# 0,1,SNC
	MOV 1,0
	LDA 1,v.rx0
	SUBZ# 2,1,SZC
	SUB 1,1
	SUBZ# 1,0,SNC
	JMP rout
	STA 0,xb
	STA 1,xa
	LDA 0,v.ry1
	SUBZ# 2,0,SZC
	JMP rout
	LDA 1,=95
	SUBZ# 0,1,SNC
	MOV 1,0
	LDA 1,v.ry0
	SUBZ# 2,1,SZC
	SUB 1,1
	SUB 0,1			; lines = -(y1-y0+1)
	MOVZL# 1,1,SZC
	JMP r1
	MOV# 1,1,SZR
	JMP rout
r1:	ADC 2,2
	ADD 2,1
	STA 1,lines
	ADD 0,1			; back to y0: y1 + lines + 1
	INC 1,1
	LDA 0,v.rp		; the pattern of the first line and of the second
	MOVZR 0,2
	MOVZR 2,2
	MOVR# 1,1,SNC		; an odd line begins with the second half
	JMP r2
	MOV 0,3
	MOV 2,0
	MOV 3,2
r2:	LDA 3,=3
	AND 3,0
	AND 3,2
	LDA 3,=fl
	ADD 3,0
	ADD 3,2
	LDA 2,0,2
	STA 2,mb
	MOV 0,2
	LDA 2,0,2
	STA 2,ma
	ADD 1,1			; place = buf + 8 * y + x / 8
	ADD 1,1
	ADD 1,1
	LDA 0,xa
	MOVZR 0,0
	MOVZR 0,0
	MOVZR 0,0
	ADD 0,1
	LDA 2,=v.buf
	ADD 1,2
	STA 2,ptr
	LDA 1,xb
	MOVZR 1,1
	MOVZR 1,1
	MOVZR 1,1
	SUB 0,1			; words to the right end
	STA 1,wide1
	LDA 3,=7
	LDA 2,xa
	AND 3,2
	LDA 0,=lm
	ADD 0,2
	LDA 0,0,2
	LDA 2,xb
	AND 3,2
	LDA 3,=rm
	ADD 3,2
	LDA 2,0,2
	MOV# 1,1,SNR
	AND 2,0
	STA 0,ml
	COM 0,0
	STA 0,nl
	STA 2,mr
	COM 2,2
	STA 2,nr
	LDA 3,=rfill1+1
	SUB 1,3
	STA 3,fill
	LDA 2,ptr
	MOV# 1,1,SNR
	JMP narrow
	JMP r3
	POOL
r3:	LDA 1,0,2
	LDA 3,nl
	AND 3,1
	LDA 0,ma
	LDA 3,ml
	AND 0,3
	ADD 3,1
	STA 1,0,2
	JMP @fill
	STA 0,6,2
	STA 0,5,2
	STA 0,4,2
	STA 0,3,2
	STA 0,2,2
	STA 0,1,2
rfill1:	LDA 3,wide1
	ADD 3,2
	LDA 1,0,2
	LDA 3,nr
	AND 3,1
	LDA 3,mr
	AND 0,3
	ADD 3,1
	STA 1,0,2
	LDA 2,ptr
	LDA 1,=8
	ADD 1,2
	STA 2,ptr
	LDA 1,mb
	STA 0,mb
	STA 1,ma
	ISZ lines
	JMP r3
rout:	JMP @back3
narrow:	LDA 1,0,2
	LDA 3,nl
	AND 3,1
	LDA 0,ma
	LDA 3,ml
	AND 0,3
	ADD 3,1
	STA 1,0,2
	LDA 1,=8
	ADD 1,2
	LDA 1,mb
	STA 0,mb
	STA 1,ma
	ISZ lines
	JMP narrow
	JMP @back3
fl:	DW 0,0xAA,0x55,0xFF
lm:	DW 0xFF,0x7F,0x3F,0x1F,0xF,7,3,1
rm:	DW 0x80,0xC0,0xE0,0xF0,0xF8,0xFC,0xFE,0xFF
	POOL
; ---- a line, both ends in the picture; the others go to line2_ in plat.c
f.line_:	STA 3,back3
	LDA 1,=64
	LDA 0,v.rx0
	SUBZ# 1,0,SZC
	JMP slow
	LDA 2,v.rx1
	SUBZ# 1,2,SZC
	JMP slow
	SUB 0,2			; dx
	SUBO 3,3		; step +1
	INC 3,3
	MOVZL# 2,2,SNC
	JMP l1
	NEG 2,2
	ADC 3,3
l1:	STA 2,dx
	STA 3,sx
	LDA 1,=96
	LDA 0,v.ry0
	SUBZ# 1,0,SZC
	JMP slow
	LDA 2,v.ry1
	SUBZ# 1,2,SZC
	JMP slow
	SUB 0,2
	LDA 3,=8
	MOVZL# 2,2,SNC
	JMP l2
	NEG 2,2
	NEG 3,3
l2:	STA 3,sy
	NEG 2,3
	STA 3,dy
	LDA 1,dx
	ADD 1,3
	STA 3,er
	SUBZ# 2,1,SNC		; points = the longer side + 1
	MOV 2,1
	COM 1,1
	STA 1,lines
	ADD 0,0
	ADD 0,0
	ADD 0,0
	LDA 1,v.rx0
	MOV 1,2
	LDA 3,=7
	AND 3,2
	LDA 3,=v.BT
	ADD 3,2
	LDA 3,0,2
	STA 3,bit
	MOVZR 1,1
	MOVZR 1,1
	MOVZR 1,1
	ADD 1,0
	LDA 2,=v.buf
	ADD 0,2
l3:	LDA 0,0,2
	LDA 1,bit
	COM 1,3
	AND 3,0
	ADD 1,0
	STA 0,0,2
	ISZ lines
	JMP l9
	JMP @back3
l9:	LDA 0,er
	MOVZL 0,1		; f = 2 e
	STA 1,ff
	LDA 3,dy
	ADC 3,1			; f - dy - 1
	MOVL# 1,1,SZC
	JMP l5
	ADD 3,0
	LDA 1,bit		; one block to the side
	LDA 3,sx
	MOVL# 3,3,SZC
	JMP l4
	MOVZR 1,1,SNC
	JMP l6
	LDA 1,=128
	INC 2,2
l6:	STA 1,bit
	JMP l5
l4:	MOVZL 1,1
	LDA 3,=256
	SUB# 3,1,SZR
	JMP l7
	LDA 1,=1
	NEG 2,2
	COM 2,2
l7:	STA 1,bit
l5:	LDA 1,ff
	LDA 3,dx
	SUB 3,1			; f - dx
	MOVL# 1,1,SNC
	JMP l8
	ADD 3,0
	LDA 3,sy
	ADD 3,2
l8:	STA 0,er
	JMP l3
; the same with ends outside of the picture: the place of every point is made anew
slow:	LDA 0,v.rx0
	JSR sext
	STA 0,xx
	LDA 0,v.rx1
	JSR sext
	LDA 1,xx
	SUB 1,0			; dx
	SUBO 3,3
	INC 3,3
	MOVZL# 0,0,SNC
	JMP n1
	NEG 0,0
	ADC 3,3
n1:	STA 0,dx
	STA 3,sx
	LDA 0,v.ry0
	JSR sext
	STA 0,yy
	LDA 0,v.ry1
	JSR sext
	LDA 1,yy
	SUB 1,0
	SUBO 3,3
	INC 3,3
	MOVZL# 0,0,SNC
	JMP n2
	NEG 0,0
	ADC 3,3
n2:	STA 3,sy
	NEG 0,3
	STA 3,dy
	LDA 1,dx
	ADD 1,3
	STA 3,er
	SUBZ# 0,1,SNC
	MOV 0,1
	COM 1,1
	STA 1,lines
	JMP n3
	POOL
n3:	LDA 1,xx
	LDA 0,=64
	SUBZ# 0,1,SZC
	JMP n4
	LDA 2,yy
	LDA 0,=96
	SUBZ# 0,2,SZC
	JMP n4
	ADD 2,2
	ADD 2,2
	ADD 2,2
	LDA 3,=7
	AND 1,3
	LDA 0,=v.BT
	ADD 0,3
	LDA 0,0,3
	MOVZR 1,1
	MOVZR 1,1
	MOVZR 1,1
	ADD 1,2
	LDA 3,=v.buf
	ADD 3,2
	LDA 1,0,2
	COM 0,3
	AND 3,1
	ADD 0,1
	STA 1,0,2
n4:	ISZ lines
	JMP n5
	JMP @back3
n5:	LDA 0,er
	MOVZL 0,1
	STA 1,ff
	LDA 3,dy
	ADC 3,1
	MOVL# 1,1,SZC
	JMP n6
	ADD 3,0
	LDA 1,xx
	LDA 3,sx
	ADD 3,1
	STA 1,xx
n6:	LDA 1,ff
	LDA 3,dx
	SUB 3,1
	MOVL# 1,1,SNC
	JMP n7
	ADD 3,0
	LDA 1,yy
	LDA 3,sy
	ADD 3,1
	STA 1,yy
n7:	STA 0,er
	JMP n3
sext:	LDA 1,=128		; a byte with its sign
	LDA 2,=0xFF00
	AND# 1,0,SZR
	ADD 2,0
	JMP 0,3
	POOL
; ---- the way of one ray through the maze, up to 60 steps
f.march_:	STA 3,back3
	LDA 0,=0-60
	STA 0,cnt
k1:	LDA 0,v.mx
	LDA 1,v.ml
	ADD 1,0
	STA 0,v.mx
	LDA 2,v.my
	LDA 1,v.mz
	ADD 1,2
	STA 2,v.my
	MOVS 2,2
	LDA 3,=7
	AND 3,2
	LDA 1,=v.MZ
	ADD 1,2
	LDA 1,0,2
	MOVS 0,2
	AND 3,2
	LDA 3,=v.BIT1
	ADD 3,2
	LDA 0,0,2
	AND# 0,1,SZR
	JMP k2
	ISZ cnt
	JMP k1
	ADC 0,0
	STA 0,cnt
k2:	LDA 0,cnt
	LDA 1,=61
	ADD 1,0
	STA 0,v.mn
	JMP @back3
	POOL
; ---- a small picture made larger. The eight columns: first word and masks for two words, made once; every row of the picture once; then only words
f.draw_:	STA 3,back3
	LDA 0,v.pp
	STA 0,src
	LDA 0,v.ps
	MOV# 0,0,SNR
	JMP @back3
	LDA 1,v.ry0
	SUB 0,1
	LDA 3,=255
	AND 3,1
	STA 1,dy0
	LDA 1,v.rx0
	MOVZR 0,2
	SUB 2,1
	AND 3,1
	STA 1,xx
	NEG 0,2
	STA 2,rows
	STA 2,cnt
	MOV 0,1
	LDA 0,=2048
	JSR div			; d = 2048 / size
	LDA 0,dq
	STA 0,dd
	LDA 1,=cols+23		; empty columns
	LDA 3,=0-24
	SUB 0,0
	BLKS
	LDA 2,=cols
	SUB 0,0
	STA 0,ff
c1:	LDA 1,xx
	LDA 3,=64
	SUBZ# 3,1,SZC
	JMP c4
	STA 2,keep3
	LDA 3,=7
	MOV 1,2
	AND 3,2
	LDA 3,=v.BT
	ADD 3,2
	LDA 0,0,2		; bit
	LDA 2,keep3
	MOVZR 1,1
	MOVZR 1,1
	MOVZR 1,1
	INC 1,1			; word + 1, 0 = nothing yet
	LDA 3,0,2
	MOV# 3,3,SNR
	STA 1,0,2
	MOV# 3,3,SNR
	MOV 1,3
	SUB# 1,3,SZR
	JMP c3
	LDA 1,1,2
	ADD 0,1
	STA 1,1,2
	JMP c4
c3:	LDA 1,2,2
	ADD 0,1
	STA 1,2,2
c4:	LDA 1,xx
	INC 1,1
	LDA 3,=255
	AND 3,1
	STA 1,xx
	LDA 0,ff
	LDA 1,dd
	ADD 1,0
	LDA 1,=256
	LDA 3,=3
c5:	SUBZ# 1,0,SNC
	JMP c6
	SUB 1,0
	ADD 3,2
	JMP c5
c6:	STA 0,ff
	ISZ cnt
	JMP c1
	SUB 0,0
	STA 0,ff
	ADC 0,0
	STA 0,old1
; the lines
g1:	LDA 0,ff
	MOVS 0,2
	LDA 3,=255
	AND 3,2
	LDA 1,ff
	LDA 3,dd
	ADD 3,1
	STA 1,ff
	LDA 1,dy0
	LDA 3,=96
	SUBZ# 3,1,SZC
	JMP g9
	LDA 1,old1
	SUB# 1,2,SNR
	JMP g5
	STA 2,old1		; a new row: collect its words
	LDA 3,src
	ADD 3,2
	LDA 0,0,2
	STA 0,rowb
	MOV# 0,0,SNR
	JMP g9
	STA 0,bit
	SUB 0,0
	LDA 1,=ln+7
	LDA 3,=0-8
	BLKS
	LDA 2,=cols
	LDA 0,=8
	STA 0,cnt
g2:	LDA 0,bit
	ADD 0,0
	STA 0,bit
	LDA 1,=256
	AND# 1,0,SNR
	JMP g4
	LDA 3,0,2
	MOV# 3,3,SNR
	JMP g4
	LDA 1,=ln-1
	ADD 1,3
	LDA 0,0,3
	LDA 1,1,2
	ADD 1,0
	STA 0,0,3
	LDA 0,1,3
	LDA 1,2,2
	ADD 1,0
	STA 0,1,3
g4:	LDA 3,=3
	ADD 3,2
	DSZ cnt
	JMP g2
g5:	LDA 0,rowb
	MOV# 0,0,SNR
	JMP g9
	LDA 2,dy0
	ADD 2,2
	ADD 2,2
	ADD 2,2
	LDA 3,=v.buf
	ADD 3,2
	STA 2,ptr
	LDA 3,=ln
	LDA 0,=0-8
	STA 0,cnt
g6:	LDA 1,0,3
	MOV# 1,1,SNR
	JMP g7
	STA 3,keep3
	LDA 0,0,2
	COM 1,3
	AND 3,0
	ADD 1,0
	STA 0,0,2
	LDA 3,keep3
g7:	INC 2,2
	INC 3,3
	ISZ cnt
	JMP g6
g9:	LDA 1,dy0
	INC 1,1
	LDA 3,=255
	AND 3,1
	STA 1,dy0
	ISZ rows
	JMP g1
	JMP @back3
	POOL
cols:	DS 24
ln:	DS 9
xa:	DS 1
xb:	DS 1
lines:	DS 1
ma:	DS 1
mb:	DS 1
ml:	DS 1
nl:	DS 1
mr:	DS 1
nr:	DS 1
ptr:	DS 1
wide1:	DS 1
fill:	DS 1
back3:	DS 1
dx:	DS 1
dy:	DS 1
sx:	DS 1
sy:	DS 1
er:	DS 1
ff:	DS 1
bit:	DS 1
src:	DS 1
dy0:	DS 1
xx:	DS 1
rows:	DS 1
cnt:	DS 1
dd:	DS 1
old1:	DS 1
rowb:	DS 1
keep3:	DS 1
yy:	DS 1
