; cart.s : what lies at the beginning of the cartridge: brings the packed program to the memory, switches the cartridge off and unpacks it
	ORG $C000
	ORCC #$50
	STA $FFDA		; 64 KB
	STA $FFDD
	LDS #$2100
	LEAX mover,PCR		; the piece that moves it runs in low memory
	LDY #$0200
a@	LDD ,X++
	STD ,Y++
	CMPY #$0220
	BNE a@
	LDX #$C000
	LDY #$6000
	JMP $0200
mover	STA $FFDE		; from the cartridge
	LDD ,X
	STA $FFDF		; to the memory: 8000 to 9FFF only exists while the cartridge is away
	STD ,Y++
	LEAX 2,X
	CMPX #$FF00
	BNE mover
	JMP here-$6000
here	LDX #$0400		; an empty picture
e@	CLR ,X+
	CMPX #$1C00
	BNE e@
	LDX #ports		; the ports and the picture chip: 256 x 192 points, picture at 0400
	LEAX -$6000,X
b@	LDY ,X++
	BEQ c@
	LDA ,X+
	STA ,Y
	BRA b@
c@	LDX #parts-$6000
d@	LDU ,X++
	BEQ go
	LDY ,X++
	PSHS X
	LBSR UNLZ
	PULS X
	BRA d@
go	JMP $2140
ports	FDB $FF01
	FCB $30
	FDB $FF00
	FCB 0
	FDB $FF01
	FCB $34
	FDB $FF03
	FCB $30
	FDB $FF02
	FCB $FF
	FDB $FF03
	FCB $34
	FDB $FF21
	FCB $30
	FDB $FF20
	FCB $FE
	FDB $FF21
	FCB $34
	FDB $FF23
	FCB $30
	FDB $FF22
	FCB $F8
	FDB $FF23
	FCB $3C
	FDB $FF20
	FCB 2
	FDB $FFC0
	FCB 0
	FDB $FFC3
	FCB 0
	FDB $FFC5
	FCB 0
	FDB $FFC6
	FCB 0
	FDB $FFC9
	FCB 0
	FDB $FFCA
	FCB 0
	FDB $FFCC
	FCB 0
	FDB $FFCE
	FCB 0
	FDB $FFD0
	FCB 0
	FDB $FFD2
	FCB 0
	FDB $FFDA
	FCB 0
	FDB $FFDD
	FCB 0
	FDB $FFDF		; memory everywhere
	FCB 0
	FDB 0
	INCLUDE unlz6809.s
parts	EQU *
	INCLUDE parts.s
