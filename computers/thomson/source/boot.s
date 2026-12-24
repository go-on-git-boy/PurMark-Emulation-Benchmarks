; boot.s : bank 0 of the cartridge: brings the program from banks 1 and 2 to the memory from 2140 on and leaves bank 3 with the tables in place
	ORG $B000
go	ORCC #$50
	LDS #$A000
	LDA #1			; an empty screen first: the points, then the colours
c@	STA $A7C0
	LDX #0
	TFR X,Y
d@	STY ,X++
	CMPX #$2000
	BNE d@
	DECA
	BPL c@
	LDX #copy
	LDY #$9F00
a@	LDA ,X+
	STA ,Y+
	CMPX #copyend
	BNE a@
	JMP $9F00
; this part runs in memory

copy	LDY #$2140
	LDA $BFFD
	BSR one
	LDA $BFFE
	BSR one
	LDA $BFFF
	JMP $2140

one	LDX #$B000		; not the addresses that change the bank
b@	LDD ,X++
	STD ,Y++
	CMPX #$BFF0
	BNE b@
	LDX #$C000
c@	LDD ,X++
	STD ,Y++
	CMPY #$9E00
	BHS r@
	CMPX #$F000
	BNE c@
r@	RTS
copyend
