; start.asm : beginning, waiting and beep, Central Data 2650
	PPSU	II
	CPSU	FL
	PPSL	WC+COM
	CPSL	RSB
	BSTA,UN	clean
	BSTA,UN	f.main_
stop:	BCTA,UN	stop
clean:	LODI,R1	VARS/256		; nothing in the memory of the game
	STRA,R1	cl.
	LODI,R1	0
	STRA,R1	cl.+1
	LODI,R3	VARS%256
c1:	LODI,R0	0
c2:	STRA,R0	*cl.,R3
	BIRR,R3	c2
	LODA,R1	cl.
	CPSL	C
	ADDI,R1	1
	STRA,R1	cl.
	COMI,R1	0x40
	BCFR,EQ	c1
	RETC,UN
cl.:	DW	0
; the computer has no clock: one 60th of a second is waited here (1.18 MHz, three beats for a step of the processor)
f.now:	LODI,R1	26
w1:	LODI,R2	125
w2:	BDRR,R2	w2
	BDRR,R1	w1
	LODI,R3	1
	CPSL	C
	LODA,R2	v.tick+1
	ADDI,R2	1
	STRA,R2	v.tick+1
	LODA,R1	v.tick
	ADDI,R1	0
	STRA,R1	v.tick
	RETC,UN
; the loudspeaker beeps by itself as long as the seventh switch is on
f.beep_:	LODA,R0	v.beep_.0
	RRL,R0
	RRL,R0
	RRL,R0
	ANDI,R0	8
	IORI,R0	7
	WRTD,R0
	RETC,UN
