; maths.s : what the compiler's code asks for. Made new, so nothing of the compiler's own library is in the game
	EXPORT DIV16
	EXPORT SDIV16
	EXPORT MUL16
	EXPORT MUL16BY10
	EXPORT shiftByteRightUnsigned
	SECTION code

; X / D without a sign: X = result, D = rest
DIV16	PSHS D
	PSHS X
	LDX #16
	LDD #0
a@	ASL 1,S
	ROL ,S
	ROLB
	ROLA
	CMPD 2,S
	BLO b@
	SUBD 2,S
	INC 1,S
b@	LEAX -1,X
	BNE a@
	PULS X
	LEAS 2,S
	RTS

; the same with signs, the rest has the sign of X
SDIV16	PSHS D,X
	TSTA
	BPL a@
	NEGA
	NEGB
	SBCA #0
a@	PSHS D
	LDD 4,S
	BPL b@
	NEGA
	NEGB
	SBCA #0
b@	TFR D,X
	PULS D
	BSR DIV16
	TST 2,S
	BPL c@
	NEGA
	NEGB
	SBCA #0
c@	EXG D,X
	PSHS D
	LDA 2,S
	EORA 4,S
	PULS D
	BPL d@
	NEGA
	NEGB
	SBCA #0
d@	EXG D,X
	LEAS 4,S
	RTS

; D * X in D, X stays
MUL16	PSHS D,X
	LDB 3,S
	MUL
	PSHS B
	LDA 2,S
	LDB 3,S
	MUL
	ADDB ,S+
	PSHS B
	LDA 2,S
	LDB 4,S
	MUL
	ADDA ,S+
	LEAS 2,S
	PULS X,PC

MUL16BY10 PSHS D
	ASLB
	ROLA
	ASLB
	ROLA
	ADDD ,S++
	ASLB
	ROLA
	RTS

; the byte on the stack moved right D times, in B. Takes the byte away
shiftByteRightUnsigned TFR B,A
	LDB 2,S
	TSTA
	BEQ b@
a@	LSRB
	DECA
	BNE a@
b@	PULS X
	LEAS 1,S
	JMP ,X
	ENDSECTION
