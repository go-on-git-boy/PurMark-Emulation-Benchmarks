; start.s : for testing only: what the first processor does when it is switched on: brings the first sector of the disk to 0100 and starts it
	ORG $FE00
	ORCC #$50
again	EQU *
	LDS #$2000
	LDA #$80
	STA $FD1D
	CLR $FD1C
	LDA #8
	BSR cmd
	LDA #1
	STA $FD1A
	LDX #$0100
	LDA #$80
	STA $FD18
d@	LDA $FD1F
	BMI g@
	BITA #$40
	BEQ d@
	LDA $FD18		; not ready yet: once more
	BITA #$9C
	BNE again
	JMP $0100
g@	LDA $FD1B
	STA ,X+
	BRA d@
cmd	STA $FD18
	LDB #20
a@	DECB
	BNE a@
b@	LDA $FD18
	BITA #1
	BNE b@
	RTS
