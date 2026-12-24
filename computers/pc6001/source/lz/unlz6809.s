; unlz6809.s : unpacks what lz.c made. U = packed data, Y = where to. Uses B as a counter, U ends behind the data
UNLZ	LDA #128
	STA lzbyte,PCR
	LDD #0
	STD lzdist,PCR
lzrun	BSR lzlen
lz1@	LDA ,U+
	STA ,Y+
	LEAX -1,X
	BNE lz1@
	BSR lzbit
	BCS lznew
	BSR lzlen		; the same distance again
	BRA lzcopy
lznew	BSR lzlen
	TFR X,D
	TSTA
	BNE lzend
	DECB
	TFR B,A
	LDB ,U+
	COMA			; minus the distance less 1, less 1
	COMB
	STD lzdist,PCR
	BSR lzlen
	LEAX 1,X
lzcopy	PSHS U
	LDD lzdist,PCR
	LEAU D,Y
lz2@	LDA ,U+
	STA ,Y+
	LEAX -1,X
	BNE lz2@
	PULS U
	BSR lzbit
	BCS lznew
	BRA lzrun
lzend	RTS
lzlen	LDX #1			; a length to X
lz3@	BSR lzbit
	BCS lzend
	BSR lzbit
	TFR X,D
	ROLB
	ROLA
	TFR D,X
	BRA lz3@
lzbit	LSL lzbyte,PCR		; the next bit to carry; the last 1 in the byte marks its end
	BNE lz4@
	LDA ,U+
	ROLA
	STA lzbyte,PCR
lz4@	RTS
lzbyte	FCB 128
lzdist	FDB 0
