; start.asm : drawing and multiplying for the PDP-1
START:	JSP	f.main_
	HLT
; a*b/256 and a*b, b has 8 bits: eight steps of the multiplier
f.mulf:	DAC	r.mulf
	LAC	v.mulf.0
	SPA
	JMP	mf1
	LIO	v.mulf.1
	CLA
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	MUS	v.mulf.0
	JMPI	r.mulf
mf1:	CMA
	DAC	t.mulf
	LIO	v.mulf.1
	CLA
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	MUS	t.mulf
	CMA
	ADD	=0
	JMPI	r.mulf
f.mull:	DAC	r.mull
	LAC	v.mull.0
	SPA
	CMA
	DAC	t.mull
	LIO	v.mull.1
	CLA
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	MUS	t.mull
	RCL	8
	DAC	t.mull
	LAC	v.mull.0
	SMA
	JMP	ml1
	LAC	t.mull
	CMA
	ADD	=0
	JMPI	r.mull
ml1:	LAC	t.mull
	JMPI	r.mull
; the display needs 50 microseconds for a point: the parts below never give it two points faster than that
f.line_:	DAC	r.line_
	LAC	v.line_n
	CMA
	DAC	v.line_n
ln1:	LAC	v.line_y
	ADD	v.line_b
	DAC	v.line_y
	LAC	v.line_x
	ADD	v.line_a
	DAC	v.line_x
	LIO	v.line_y
	DPY
	ISP	v.line_n
	JMP	ln1
	JMPI	r.line_
; 5 by 6 points: two words, in each three rows of five
f.glyph_:	DAC	r.glyph_
	LAWI	2
	DAC	t.half
gl1:	LIOI	v.show_p
	DIO	t.bits
	IDX	v.show_p
	LAWI	3
	DAC	t.row
gl2:	LAC	v.show_x
	DAC	t.x
	LAWI	5
	DAC	t.col
gl3:	LIO	t.bits
	SPI
	JMP	gdot
gl5:	RIL	1
	DIO	t.bits
	LAC	t.x
	ADD	v.show_s
	DAC	t.x
	ISP	t.col
	JMP	gl3
	LAC	v.show_y
	SUB	v.show_s
	DAC	v.show_y
	ISP	t.row
	JMP	gl2
	ISP	t.half
	JMP	gl1
	JMPI	r.glyph_
gdot:	LAC	t.x
	LIO	v.show_y
	DPY
	LIO	t.bits
	JMP	gl5
f.at_:	DAC	r.at_
	LAC	v.at_.0
	ADD	v.at_.0
	ADD	=PICS
	JMPI	r.at_
