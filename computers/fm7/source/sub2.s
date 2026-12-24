; sub2.s : the second processor's work: widens the picture and writes it to the green third of the picture memory; blue and red choose the colours of whole lines
	ORG $C100
	LDA #$D0
	TFR A,DP		; its own variables, at D0F0
	SETDP $D0
TAB	EQU $C400
n	EQU $D0F0
v	EQU $D0F1
w	EQU $D0F2
	LDX #TAB		; every byte twice as wide, as a word
	CLR <n
a@	LDA <n
	LDY #8
u@	LSLA
	PSHS CC
	ROL 1,X
	ROL ,X
	PULS CC
	ROL 1,X
	ROL ,X
	LEAY -1,Y
	BNE u@
	LEAX 2,X
	INC <n
	BNE a@
	LDA $D409
	LDX #0
	LDD #0
b@	STD ,X++
	CMPX #$C000
	BNE b@
	LDA $D408		; picture on
wait	CLR $D380
	LDA $D40A		; ready
p@	LDB $D380
	BEQ p@
	LDU #$D384
	CMPB #2
	BEQ bands
	LDY $D382		; 1: so many lines of the picture to there
l@	LDA #32
	STA <n
c@	LDB ,U+
	LDX #TAB
	ABX
	ABX
	LDD ,X
	STD ,Y++
	DEC <n
	BNE c@
	LEAY 16,Y
	DEC $D381
	BNE l@
	BRA wait
bands	LDY #14*80+8		; 2: number of lines, which of the four colours, and so on up to 0
d@	LDB ,U+
	BEQ wait
	STB <n
	LDB ,U+
	STB <w
e@	LDB <w
	STB <v
	CLRA			; blue
	LSR <v
	BCC f@
	COMA
f@	TFR Y,X
	BSR g@
	CLRA			; red
	LSR <v
	BCC h@
	COMA
h@	LEAX $4000,Y
	BSR g@
	LEAY 80,Y
	DEC <n
	BNE e@
	BRA d@
g@	TFR A,B
	PSHS U
	LDU #32
i@	STD ,X++
	LEAU -1,U
	CMPU #0
	BNE i@
	PULS U,PC
