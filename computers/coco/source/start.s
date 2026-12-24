; start.s : Tandy Color Computer and Dragon with 64 KB: the beginning of the program in memory, the clock and the loudspeaker
	IMPORT _pc_main
	IMPORT _music
	EXPORT _now
	IMPORT s_bss
	IMPORT s_initgl
	EXPORT start
	SECTION vars,constant
; $2117: what the loudspeaker gets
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
	LDA #$7E		; the interrupt goes on here, once a picture
	STA $010C
	STX $010D
	LDB #$3B		; no other interrupt does anything
	STB $010F
	STB $0109
	LDA $FF02		; an old request away
	LDA #$35
	STA $FF03
	ANDCC #$EF
	JMP _pc_main

irq	LDA $FF02
	LDX _tick
	LEAX 1,X
	STX _tick
	JSR _music
	LDX _tone
	BEQ r@
	LDB #6			; a short piece of the tone
c@	TFR X,Y
d@	LEAY -1,Y
	BNE d@
	LDA <$17
	EORA #$78
	STA <$17
	STA $FF20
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
