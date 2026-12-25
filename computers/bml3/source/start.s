; start.s : Hitachi Basic Master Level 3 with 60 KB: the beginning of the program in memory, the clock and the loudspeaker
	IMPORT _pc_main
	IMPORT _music
	EXPORT _now
	IMPORT s_bss
	IMPORT s_initgl
	EXPORT start
	SECTION vars,constant
; $4417: what the loudspeaker gets
_tick	EQU $4418
_tone	EQU $441A		; half a wave in steps of 8 clocks, 0: silent
	EXPORT _tick
	EXPORT _tone
	ENDSECTION
	SECTION begin

start	ORCC #$50
	LDS #$DFF0
	LDA #$44
	TFR A,DP
	LDA #$80
	STA $FFD4		; clock off
	CLR $FFC1		; memory instead of the computer's own programs, from A000 on and at the interrupt addresses
	LDA #$FF
	STA $FFC0
	LDA #$04
	STA $FFC1
	LDA #$C1
	STA $FFC0
	LDA #$C3
	STA $FFC0
	LDX #$4400		; empty memory: the first page, and what lies behind the program
a@	CLR ,X+
	CMPX #$4430
	BNE a@
	LDX #$A000
b@	CLR ,X+
	CMPX #$DF00
	BLO b@
	JSR s_initgl
	LDX #irq
	STX $FFF6		; the fast interrupt goes on here, 60 times a second
	LDX #none
	STX $FFF8
	STX $FFFC
	LDA $FFCA		; an old request away
	CLR $FFD4
	ANDCC #$BF
	JMP _pc_main

irq	PSHS D,X,Y,U		; the fast interrupt keeps nothing by itself
	LDA $FFCA
	LDX <$18
	LEAX 1,X
	STX <$18
	JSR _music
	LDX <$1A
	BEQ r@
	LDB #6			; a short piece of the tone
c@	TFR X,Y
d@	LEAY -1,Y
	BNE d@
	LDA <$17
	EORA #$80
	STA <$17
	STA $FFD3
	DECB
	BNE c@
r@	PULS D,X,Y,U
none	RTI

_now	LDD $4418
	CMPD $4418
	BNE _now
	RTS
	ENDSECTION

	SECTION initgl_end
	RTS
	ENDSECTION
