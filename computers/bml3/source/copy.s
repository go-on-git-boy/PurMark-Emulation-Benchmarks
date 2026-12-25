; copy.s
	EXPORT _copy_out
	IMPORT _buf
	IMPORT _paint
	SECTION code
; the picture to the screen: 172 lines from line 16 on, in the middle of the 40 bytes. The eight lines of a row lie 1024 bytes apart. Each line gets its colour

_copy_out PSHS U,Y
	LDU #_buf
	LDY #$400+2*40+4+16
	LDX #_paint
	STX <$1C
	LDA #172
	STA <$09
l@	LDX <$1C
	LDA ,X+
	STA $FFD8
	STX <$1C
	PULU D,X
	STD -16,Y
	STX -14,Y
	PULU D,X
	STD -12,Y
	STX -10,Y
	PULU D,X
	STD -8,Y
	STX -6,Y
	PULU D,X
	STD -4,Y
	STX -2,Y
	PULU D,X
	STD ,Y
	STX 2,Y
	PULU D,X
	STD 4,Y
	STX 6,Y
	PULU D,X
	STD 8,Y
	STX 10,Y
	PULU D,X
	STD 12,Y
	STX 14,Y
	LEAY $400,Y
	CMPY #$2400
	BLO m@
	LEAY -$2000+40,Y
m@	DEC <$09
	BNE l@
	PULS U,Y,PC
	ENDSECTION
