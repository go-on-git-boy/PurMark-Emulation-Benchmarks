; sub.s : for testing only: what the second processor does when it is switched on: waits for the one command that the game uses
	ORG $D800
	ORCC #$50
	LDS #$D37E
	LDX #$D380
a@	CLR ,X+
	CMPX #$D400
	BNE a@
	LDA $D40A
b@	LDA $D382
	CMPA #$3F
	BNE b@
	LDA $D38B
	CMPA #$93
	BNE b@
	JSR [$D38C]
	BRA b@
nmi	RTI
	FILL 0,$FFF0-*
	FDB 0,nmi,nmi,nmi,nmi,nmi,nmi,$D800
