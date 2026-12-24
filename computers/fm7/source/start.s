; start.s : Fujitsu FM-7: the beginning of the program in memory and the clock
	IMPORT _pc_main
	IMPORT _music
	EXPORT _now
	IMPORT s_bss
	IMPORT s_initgl
	EXPORT start
	SECTION vars,constant
; $2117: a part of the clock
_tick	EQU $2118
	EXPORT _tick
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
	STX $FFF8		; the interrupt goes on here, every 2.0345 thousandths of a second
	LDA $FD03
	LDA #4
	STA $FD02
	ANDCC #$EF
	JMP _pc_main

irq	LDA $FD03
	LDA <$17		; 26 of 256: 49.9 times a second
	ADDA #26
	STA <$17
	BCC r@
	LDX _tick
	LEAX 1,X
	STX _tick
	JSR _music
r@	RTI

_now	LDD $2118
	CMPD $2118
	BNE _now
	RTS
	ENDSECTION

	SECTION initgl_end
	RTS
	ENDSECTION
