; start.asm : beginning, clock, line to the terminal and arithmetic, Heathkit H11 (LSI-11)
	ORG 4			; an address that nobody answers: the clock has no switch
	DW trap,0xE0
	ORG 0x30		; letter from the terminal: nothing
	DW none,0xE0
	DW send,0xE0
	ORG 0x40
	DW beat,0xE0
	ORG 0x200
START:	MTPS #0xE0
	MOV #0x200,SP
	MOV #VARS,R1
s1:	CLR (R1)+
	CMP R1,#VARSEND
	BLO s1
	MOV #QUEUE,@#head
	MOV #QUEUE,@#tail
	MOV #0x40,@#0xFF66	; the clock of the mains, 60 beats, with a switch or without
	MTPS #0
	JSR PC,@#f.main_
	HALT
trap:	RTI
none:	TSTB @#0xFF72
	RTI
beat:	INC @#v.tick
	RTI
; the line has sent a letter: the next one out of the queue of 1024
send:	MOV R0,-(SP)
	MOV @#tail,R0
	CMP R0,@#head
	BEQ e1
	MOVB (R0)+,@#0xFF76
	CMP R0,#QUEUE+1024
	BLO e2
	MOV #QUEUE,R0
e2:	MOV R0,@#tail
	MOV (SP)+,R0
	RTI
e1:	CLR @#0xFF74
	MOV (SP)+,R0
	RTI
; a letter into the queue; waits while it is full
f.out_:	MOV @#head,R1
	MOVB @#v.ob,(R1)+
	CMP R1,#QUEUE+1024
	BLO o1
	MOV #QUEUE,R1
o1:	CMP R1,@#tail
	BEQ o1
	MOV R1,@#head
	MOV #0x40,@#0xFF74
	RTS PC
h.shl:	TST R1
	BEQ m9
s2:	ASL R0
	SOB R1,s2
	RTS PC
h.shru:	TST R1
	BEQ m9
s3:	CLC
	ROR R0
	SOB R1,s3
	RTS PC
h.shrs:	TST R1
	BEQ m9
s4:	ASR R0
	SOB R1,s4
	RTS PC
; R0 = R0 * R1
h.mul:	TST R1
	BPL m1
	NEG R1
	NEG R0
m1:	CMP R1,R0
	BLOS m2
	TST R0
	BMI m2
	MOV R1,R2		; the smaller one is taken apart
	MOV R0,R1
	MOV R2,R0
m2:	MOV R0,R2
	CLR R0
m3:	CLC
	ROR R1
	BCC m4
	ADD R2,R0
m4:	ASL R2
	TST R1
	BNE m3
m9:	RTS PC
; R0 / R1: result in R2, the rest in R0. Without sign
div:	MOV #16,R3
	MOV R0,R2
	CLR R0
	TSTB R2			; so many zeros in front are left out in one go
	CMP R2,#256
	BHIS d1
	SWAB R2
	MOV #8,R3
d1:	ASL R2
	ROL R0
	BCS d3
	CMP R0,R1
	BLO d2
d3:	SUB R1,R0
	INC R2
d2:	SOB R3,d1
	RTS PC
h.divu:	JSR PC,@#div
	MOV R2,R0
	RTS PC
h.modu:	JMP @#div
h.divs:	MOV R0,R4
	XOR R1,R4
	JSR PC,@#plus
	JSR PC,@#div
	MOV R2,R0
v1:	TST R4
	BPL m9
	NEG R0
	RTS PC
h.mods:	MOV R0,R4
	JSR PC,@#plus
	JSR PC,@#div
	BR v1
plus:	TST R1
	BPL p1
	NEG R1
p1:	TST R0
	BPL m9
	NEG R0
	RTS PC
f.clear_:	MOV #v.buf,R0
	MOV #192,R1
c1:	CLR (R0)+
	SOB R1,c1
	RTS PC
head:	DW 0
tail:	DW 0
