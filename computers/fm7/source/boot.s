; boot.s : the first sector of the disk. The computer brings it to 0100 and starts it; it loads the rest itself, straight from the disk chip
	ORG $0100
	ORCC #$50
	LDS #$2100
	CLR $FD02		; no interrupts
	STA $FD0F		; memory in place of the BASIC
	LDA #$80
	STA $FD1D		; drive 0, motor on
	CLR $FD1C
	CLRA
	TFR A,DP
	STA <$F1		; side, track; sector 1 is this one
	STA <$F2
	LDA #1
	STA <$F0
	LDA #$08		; to track 0
	BSR cmd
	LDU #list
p@	LDX ,U++
	BEQ go
	LDB ,U+
	STB <$F3		; so many sectors
s@	INC <$F0
	LDA <$F0
	CMPA #17
	BNE r2
	LDA #1
	STA <$F0
	LDB <$F1
	EORB #1
	STB <$F1
	STB $FD1C
	BNE r2
	INC <$F2
	LDA <$F2
	STA $FD1B
	LDA #$1C
	BSR cmd
r2	STX <$F4
	LDA <$F0
	STA $FD1A
	LDA #$80
	STA $FD18
d@	LDA $FD1F
	BMI g@
	BITA #$40
	BEQ d@
	BRA e@
g@	LDA $FD1B
	STA ,X+
	BRA d@
e@	LDA $FD18
	LDX <$F4
	BITA #$9C		; an error: the same sector once more
	BNE r2
	LEAX 256,X
	DEC <$F3
	BNE s@
	BRA p@
go	JMP $2140
cmd	STA $FD18
	LDB #20
w1@	DECB
	BNE w1@
w2@	LDA $FD18
	BITA #1
	BNE w2@
	RTS
	INCLUDE list.s
