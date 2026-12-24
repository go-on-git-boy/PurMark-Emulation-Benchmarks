; sub.s : the first program for the second processor, which has the picture memory. It is sent through the 128 bytes that both can see and moves itself to C000
	ORG $D380
	FCB 0,0,$3F
	FCC "YAMAUCHI"
	FCB $93,$D3,$8F,$90	; the monitor's test command: call D38F
	LEAX body,PCR
	LDY #$C000
m@	LDA ,X+
	STA ,Y+
	CMPY #$C000+last-body
	BNE m@
	JMP $C000
body	EQU *			; a receiver: takes the big program in pieces
	ORCC #$50
wait	CLR $D380
	LDA $D40A		; ready
p@	LDB $D380
	BEQ p@
	LDX $D382
	DECB
	BNE run
	LDU #$D384
	LDB $D381
c@	LDA ,U+
	STA ,X+
	DECB
	BNE c@
	BRA wait
run	JMP ,X
last	EQU *
