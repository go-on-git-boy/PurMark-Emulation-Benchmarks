; copy.s : the picture to the second processor, three lines at a time
	EXPORT _copy_out
	EXPORT _sub_start
	EXPORT _sub_bands
	IMPORT _buf
	SECTION code
halt	LDA $FD05		; waits until the other one is ready and stops it
	BMI halt
	LDA #$80
	STA $FD05
a@	LDA $FD05
	BPL a@
	RTS

_copy_out PSHS U,Y
	LDU #_buf
	LDX #$8000+14*80+8
	STX <$09
	LDA #58
	STA <$0B
l@	LBSR halt
	LDD <$09
	STD $FC82
	ADDD #240
	STD <$09
	LDY #$FC84
	LDA #12
	STA <$0C
c@	PULU D,X
	STD ,Y++
	STX ,Y++
	PULU D,X
	STD ,Y++
	STX ,Y++
	DEC <$0C
	BNE c@
	LDB #3
	LDA <$0B
	CMPA #1
	BNE d@
	LDB #1			; the last one: line 172
d@	LDA #1
	STD $FC80
	CLR $FD05
	DEC <$0B
	BNE l@
	PULS U,Y,PC

_sub_bands PSHS U,Y		; X would be easier, but this compiler hands things over on the stack
	LDU 6,S
	LBSR halt
	LDY #$FC84
e@	LDD ,U++
	STD ,Y++
	TSTA
	BNE e@
	LDA #2
	STA $FC80
	CLR $FD05
	PULS U,Y,PC

_sub_start PSHS U,Y
	LBSR halt
	LDX #sub1
	LDY #$FC80
f@	LDD ,X++
	STD ,Y++
	CMPY #$FD00
	BNE f@
	CLR $FD05
	LDU #sub2
	LDX #$C100
g@	LBSR halt
	STX $FC82
	LEAX 96,X
	LDY #$FC84
h@	LDD ,U++
	STD ,Y++
	CMPY #$FC84+96
	BNE h@
	LDD #$0160
	STD $FC80
	CLR $FD05
	CMPX #$C100+288
	BNE g@
	LBSR halt
	LDX #$C100
	STX $FC82
	LDA #2
	STA $FC80
	CLR $FD05
	PULS U,Y,PC
sub1	INCLUDEBIN sub.bin
sub2	INCLUDEBIN sub2.bin
	ENDSECTION
