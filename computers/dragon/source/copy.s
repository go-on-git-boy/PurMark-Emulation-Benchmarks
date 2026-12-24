; copy.s
	EXPORT _copy_out
	IMPORT _buf
	SECTION code
; the picture to the screen: 172 lines from line 10 on

_copy_out PSHS U,Y
	LDU #_buf
	LDY #$400+10*32+16
	LDA #172
	STA <$09
l@	PULU D,X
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
	LEAY 32,Y
	DEC <$09
	BNE l@
	PULS U,Y,PC
	ENDSECTION
