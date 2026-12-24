; start.s : Thomson MO5: the beginning of the program in memory, the clock and the loudspeaker
	IMPORT _pc_main
	IMPORT _music
	EXPORT _now
	IMPORT s_bss
	IMPORT s_initgl
	EXPORT start
	SECTION vars,constant
_tick	EQU $2118
_tone	EQU $211A		; half a wave in steps of 8 millionths of a second, 0: silent
	EXPORT _tick
	EXPORT _tone
	ENDSECTION
	SECTION begin

start	LDS #$A000
	LDA #$21
	TFR A,DP
	LDX #$2100		; empty memory: the first page, and what lies behind the program
a@	CLR ,X+
	CMPX #$2130
	BNE a@
	LDX #s_bss
b@	CLR ,X+
	CMPX #$9E00
	BLO b@
	JSR s_initgl
	LDX #irq
	STX $2061		; the monitor's interrupt goes on here, 50 times a second
	LDA #1
	STA $2063
	CLR $2019
	CLR $2037
	LDA $A7C1		; an old request away
	LDA $A7C3
	ORA #1
	STA $A7C3
	ANDCC #$EF
	JMP _pc_main

irq	LDX _tick
	LEAX 1,X
	STX _tick
	JSR _music
	LDX _tone
	BEQ r@
	LDB #6			; a short piece of the tone
c@	TFR X,Y
d@	LEAY -1,Y
	BNE d@
	LDA $A7C1
	EORA #1
	STA $A7C1
	DECB
	BNE c@
r@	RTI

_now	LDD $2118
	CMPD $2118
	BNE _now
	RTS
	ENDSECTION

	SECTION initgl_end
	RTS
	ENDSECTION
