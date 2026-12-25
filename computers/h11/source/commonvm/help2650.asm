; help2650.asm : arithmetic for gen2650.py. First number = R1 (high), R2 (low); second = R0 (high), R3 (low). The processor counts with its carry (WC) and compares without sign (COM) all the time
h.neg:	PPSL	C
	LODI,R0	0
	SUBZ	R2
	STRZ	R2
	LODI,R0	0
	SUBZ	R1
	STRZ	R1
	RETC,UN
h.add:	STRA,R0	x.
	CPSL	C
	LODZ	R3
	ADDZ	R2
	STRZ	R2
	LODA,R0	x.
	ADDZ	R1
	STRZ	R1
	RETC,UN
h.sub:	STRA,R0	x.
	PPSL	C
	LODZ	R2
	SUBZ	R3
	STRZ	R2
	LODZ	R1
	SUBA,R0	x.
	STRZ	R1
	RETC,UN
; does the second number lie above (GT), below (LT) or is it the same (EQ)
h.cmps:	EORI,R0	0x80
	EORI,R1	0x80
h.cmpu:	COMZ	R1
	BCFR,EQ	hc1
	LODZ	R3
	COMZ	R2
hc1:	RETC,UN
h.shl:	IORI,R3	0
	RETC,EQ
hs1:	CPSL	C
	RRL,R2
	RRL,R1
	BDRR,R3	hs1
	RETC,UN
h.shru:	IORI,R3	0
	RETC,EQ
hs2:	CPSL	C
	RRR,R1
	RRR,R2
	BDRR,R3	hs2
	RETC,UN
h.shrs:	IORI,R3	0
	RETC,EQ
hs3:	LODZ	R1
	RRL,R0
	RRR,R1
	RRR,R2
	BDRR,R3	hs3
	RETC,UN
; product, 16 bits. The number without sign and with few bits is taken apart
h.mul:	IORI,R0	0
	BCFR,LT	hm1
	STRA,R0	x.		; second one negative: both the other way round
	BSTA,UN	h.neg
	PPSL	C
	LODI,R0	0
	SUBZ	R3
	STRZ	R3
	LODI,R0	0
	SUBA,R0	x.
hm1:	IORI,R0	0
	BCTR,EQ	hm2
	IORI,R1	0
	BCFR,EQ	hm2
	STRA,R0	x.		; the first one is small: change places
	LODZ	R3
	STRA,R2	x.+1
	STRZ	R2
	LODA,R3	x.+1
	LODA,R1	x.
	LODI,R0	0
hm2:	STRA,R0	mh.
	STRA,R3	ml.
	LODI,R0	0
	STRA,R0	rh.
	STRA,R0	rl.
hm3:	LODA,R0	ml.
	BCFR,EQ	hm4
	LODA,R0	mh.
	BCTR,EQ	hm7
hm4:	CPSL	C
	LODA,R0	mh.
	RRR,R0
	STRA,R0	mh.
	LODA,R0	ml.
	RRR,R0
	STRA,R0	ml.
	TPSL	C
	BCFR,EQ	hm5
	CPSL	C
	LODA,R0	rl.
	ADDZ	R2
	STRA,R0	rl.
	LODA,R0	rh.
	ADDZ	R1
	STRA,R0	rh.
hm5:	CPSL	C
	RRL,R2
	RRL,R1
	BCTA,UN	hm3
hm7:	LODA,R1	rh.
	LODA,R2	rl.
	RETC,UN
; quotient and remainder. The number that is divided leaves nh nl, the quotient comes in, the remainder is in R1 R2
divide:	STRA,R1	nh.
	STRA,R2	nl.
	STRA,R0	mh.
	STRA,R3	ml.
	LODI,R3	16
	IORI,R1	0
	BCFR,EQ	hd1
	STRA,R2	nh.		; only eight bits
	STRA,R1	nl.
	LODI,R3	8
hd1:	LODI,R1	0
	LODI,R2	0
hd2:	CPSL	C
	LODA,R0	nl.
	RRL,R0
	STRA,R0	nl.
	LODA,R0	nh.
	RRL,R0
	STRA,R0	nh.
	RRL,R2
	RRL,R1
	PPSL	C
	LODZ	R2
	SUBA,R0	ml.
	STRA,R0	x.
	LODZ	R1
	SUBA,R0	mh.
	TPSL	C
	BCFR,EQ	hd3
	STRZ	R1
	LODA,R2	x.
	LODA,R0	nl.
	IORI,R0	1
	STRA,R0	nl.
hd3:	BDRA,R3	hd2
	RETC,UN
h.modu:	BCTA,UN	divide
h.divu:	BSTA,UN	divide
hq1:	LODA,R1	nh.
	LODA,R2	nl.
	RETC,UN
; with sign: the quotient is cut off towards zero, the remainder has the sign of the first number
signs:	STRA,R1	s1.
	STRA,R0	s2.
	IORI,R0	0
	BCFR,LT	hg1
	STRA,R0	x.
	PPSL	C
	LODI,R0	0
	SUBZ	R3
	STRZ	R3
	LODI,R0	0
	SUBA,R0	x.
hg1:	IORI,R1	0
	BCFR,LT	hg2
	STRA,R0	x.+1
	BSTA,UN	h.neg
	LODA,R0	x.+1
hg2:	BCTA,UN	divide
h.divs:	BSTA,UN	signs
	BSTA,UN	hq1
	LODA,R0	s1.
	EORA,R0	s2.
hg3:	BCTA,LT	h.neg
	RETC,UN
h.mods:	BSTA,UN	signs
	LODA,R0	s1.
	BCTA,UN	hg3
x.:	DS	2
mh.:	DS	1
ml.:	DS	1
rh.:	DS	1
rl.:	DS	1
nh.:	DS	1
nl.:	DS	1
s1.:	DS	1
s2.:	DS	1
