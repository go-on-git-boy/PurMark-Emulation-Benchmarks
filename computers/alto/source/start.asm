; start.asm : beginning, clock, sound, picture and arithmetic, Xerox Alto II
START:	LDA 1,=END-1		; the variables start with zero
	LDA 3,=VARS-END
	SUB 0,0
	BLKS
	JSR f.main_
halt:	JMP halt
f.now:	RCLK			; AC0 = upper word, AC1 = lower word of the clock
	MOVZL 1,1
	MOVL 0,0
	MOVZL 1,1
	MOVL 0,0
	MOVZL 1,1
	MOVL 0,0
	JMP 0,3
f.clear_:	STA 3,back
	LDA 1,=v.buf+767
	LDA 3,=0-768
	SUB 0,0
	BLKS
	JMP @back
; two short tones on the loudspeaker: half a wave = AC0 rounds, AC1 half waves
f.song:	STA 3,back
	LDA 0,=100
	LDA 1,=250
	JSR tone
	LDA 0,=66
	LDA 1,=378
	JSR tone
	JMP @back
tone:	STA 3,back2
	STA 0,wave
	STA 1,left
	SUB 0,0
o1:	COM 0,0
	STA 0,@utilout
	LDA 1,wave
o2:	NEG 1,1			; one less
	COM 1,1,SZR
	JMP o2
	DSZ left
	JMP o1
	JMP @back2
utilout:	DW 0xFE0E
; the picture: what has changed in buf goes to the screen, every block four half points wide
f.show:	STA 3,back
	LDA 0,=0-96
	STA 0,left
	LDA 2,=v.buf
	JMP s1
	POOL
s1:	LDA 3,=v.old_-v.buf
	ADD 2,3
	LDA 0,0,2
	LDA 1,0,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,1,2
	LDA 1,1,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,2,2
	LDA 1,2,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,3,2
	LDA 1,3,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,4,2
	LDA 1,4,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,5,2
	LDA 1,5,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,6,2
	LDA 1,6,3
	SUB# 0,1,SZR
	JSR change
	LDA 0,7,2
	LDA 1,7,3
	SUB# 0,1,SZR
	JSR change
	LDA 1,=8
	ADD 1,2
	ISZ left
	JMP s1
	JMP @back
change:	STA 3,ret
	LDA 1,=s1+6		; from where it was called tells which one of the eight it is
	SUB 1,3
	MOVZR 3,3
	MOVZR 3,3
	STA 2,keep
	ADD 3,2
	LDA 3,=v.old_-v.buf
	ADD 2,3
	STA 0,0,3
	LDA 3,=0-v.buf
	ADD 3,2
	ADD 2,2
	LDA 3,=v.bits
	ADD 2,3
	STA 3,to
	LDA 3,=15
	MOV 0,1
	AND 3,1
	LDA 2,=wide
	ADD 1,2
	LDA 1,0,2		; the right four blocks
	MOVZR 0,0
	MOVZR 0,0
	MOVZR 0,0
	MOVZR 0,0
	LDA 2,=wide
	ADD 0,2
	LDA 0,0,2
	LDA 2,to
	STA 0,0,2
	STA 1,1,2
	LDA 2,keep
	LDA 3,=v.old_-v.buf
	ADD 2,3
	JMP @ret
wide:	DW 0,0xF,0xF0,0xFF,0xF00,0xF0F,0xFF0,0xFFF,0xF000,0xF00F,0xF0F0,0xF0FF,0xFF00,0xFF0F,0xFFF0,0xFFFF

	POOL
back:	DS 1
back2:	DS 1
keep:	DS 1
ret:	DS 1
wave:	DS 1
left:	DS 1
to:	DS 1
; ---- arithmetic, AC0 with AC1
h.shl:	MOV# 1,1,SNR
	JMP 0,3
	ADD 0,0
	NEG 1,1
	COM 1,1
	JMP h.shl
h.shru:	MOV# 1,1,SNR
	JMP 0,3
	MOVZR 0,0
	NEG 1,1
	COM 1,1
	JMP h.shru
h.shrs:	MOV# 1,1,SNR
	JMP 0,3
	MOVL 0,2
	MOVR 0,0
	NEG 1,1
	COM 1,1
	JMP h.shrs
; AC0 / AC1: result in dq, the rest in AC0
div:	STA 3,dr
	STA 1,dv
	LDA 2,=0-16
	STA 2,dn
	MOV 0,3			; AC3 = number, the result comes in from the right
	SUB 0,0
	LDA 1,=0xFF00
	AND# 3,1,SZR
	JMP d1
	MOVS 3,3		; a small number: eight steps are enough
	LDA 1,=0-8
	STA 1,dn
d1:	LDA 1,dv
d2:	MOVZL 3,3
	MOVL 0,0,SZC
	JMP d3
	SUBZ# 1,0,SZC
d3:	SUB 1,0,SKP
	JMP d4
	INC 3,3
d4:	ISZ dn
	JMP d2
	STA 3,dq
	JMP @dr
h.divu:	STA 3,dr2
	JSR div
	LDA 0,dq
	JMP @dr2
h.modu:	JMP div
; with signs: the result has the sign of both, the rest that of the first
h.divs:	STA 3,dr2
	STA 0,ds
	STA 1,ds2
	JSR plus
	JSR div
	LDA 0,dq
	LDA 1,ds2
	MOVL# 1,1,SZC
	NEG 0,0
	JMP m1
h.mods:	STA 3,dr2
	STA 0,ds
	JSR plus
	JSR div
m1:	LDA 1,ds
	MOVL# 1,1,SZC
	NEG 0,0
	JMP @dr2
plus:	MOVL# 1,1,SZC
	NEG 1,1
	MOVL# 0,0,SZC
	NEG 0,0
	JMP 0,3
	POOL
dr:	DS 1
dr2:	DS 1
dq:	DS 1
dv:	DS 1
dn:	DS 1
ds:	DS 1
ds2:	DS 1
