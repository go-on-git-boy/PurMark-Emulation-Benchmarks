; play.s: the player. 2650. Bank 0: the film; bank 1 (PSL bit 4): the watch over the rows of the picture: r1 last row number, r2 rows shown
UV = $1800
PAL = $18D0		; 27: colours of the rows
STP = $18F8
V = $1AD0
PTR = V+0
HF = V+2
NB = V+3
H0 = V+4
H1 = V+5
TK = V+6
TA = V+7
NA = V+8
HZ = V+9
NOW = V+10
MP = V+12
DST = V+14
TAB = V+16
KK = V+18
SEG = V+19
BI = V+20
BH = V+21		; 6
SC = V+27
PIC = V+28
LATE = V+29
LOW = V+30
LS = V+31
NOW2 = STP
DOWN = STP+1		; 256 less how far down the picture begins
DUE = V+32
C0 = V+33		; 4
RES = V+37		; 4 late, 4 most in a second
HD = V+45
T0 = V+47
	org 0
	bcta un,start
	retc un			; 3
	nop
	nop
start:	lodi r0,$20		; no interrupts, stack at 0
	spsu
	lodi r0,$02		; compare as whole numbers, no carry
	lpsl
	eorz r0
	lodi r3,48
@1:	stra r0,V-1,r3
	bdrx r3,@1
	stra r0,$18FE
	lodi r0,$FF
	stra r0,$18FC
	lodi r0,$80
	stra r0,$18FD
	bsta un,dark
; how many lines has a picture: turns between two blanks
	lodi r3,3
@2:	tpsu $80		; in the blank
	bcfx eq,@2
@3:	tpsu $80
	bctx eq,@3
	bdrx r3,@2
	eorz r0
	strz r1
	strz r2
@4:	addi r1,1		; until the next blank and through it. 20 turns of 9 clocks: see HZLIM
	bcfx eq,@5
	addi r2,1
@5:	tpsu $80
	bcfx eq,@4
@6:	addi r1,1
	bcfx eq,@7
	addi r2,1
@7:	tpsu $80
	bctx eq,@6
	stra r2,T0
	lodi r0,60
	comi r2,HZLIM
	bctx lt,@8
	lodi r0,50
@8:	stra r0,HZ
	lodi r3,255-DOWN60
	comi r0,60
	bctx eq,@11
	lodi r3,255-DOWN50
@11:	stra r3,$18FC
	addi r3,1
	stra r3,DOWN
; where are the blocks of the cartridge: each begins with $A5 and its number
	lodi r2,$70
@9:	stra r2,PTR
	eorz r0
	stra r0,PTR+1
	loda r0,*PTR
	comi r0,$A5
	bcfx eq,@10
	lodi r0,1
	stra r0,PTR+1
	loda r0,*PTR
	andi r0,7
	strz r3
	lodz r2
	stra r0,BH,r3
@10:	subi r2,$10
	comi r2,$10
	bcfx eq,@9
; the stream begins behind the program
	lodi r0,$FF
	stra r0,BI
	lodi r0,hi(STREAM)
	stra r0,PTR
	lodi r0,lo(STREAM)
	stra r0,PTR+1
	lodi r0,hi(NOTES)
	stra r0,MP
	lodi r0,lo(NOTES)
	stra r0,MP+1
	bsta un,note
	ppsl $10
	lodi r1,$FD
	lodi r2,3
	lodi r3,$FF
	cpsl $10
; the title: 40 tenths
	eorz r0
	stra r0,TK
	bsta un,first
	bsta un,show
	lodi r0,40
	bsta un,wait
	bsta un,less
; four scenes: 5 tenths dark, 100 pictures
scene:	bsta un,dark
	bsta un,sum
	loda r0,SC
	addi r0,1
	stra r0,SC
	eorz r0
	stra r0,LATE
	stra r0,LOW
	stra r0,LS
	bsta un,first
	lodi r0,5
	stra r0,DUE
	bsta un,wait
	bsta un,show
	lodi r0,99
	stra r0,PIC
@1:	loda r0,DUE
	addi r0,1
	stra r0,DUE
	loda r3,TK
	comz r3
	bcfx lt,@2		; due < now: too late
	loda r0,LATE
	addi r0,1
	stra r0,LATE
	loda r0,LS
	addi r0,1
	stra r0,LS
	coma r0,LOW
	bcfx gt,@2
	stra r0,LOW
@2:	loda r0,DUE
	bsta un,wait
	bsta un,sprites
	bsta un,signs
	bsta un,poll
	loda r0,PIC
	subi r0,1
	stra r0,PIC
	bsta un,poll
	lodi r3,90		; a new second every ten pictures
@3:	coma r3,PIC
	bctx eq,@4
	subi r3,10
	bcfx eq,@3
	bctx un,@5
@4:	eorz r0
	stra r0,LS
@5:	bsta un,poll
	loda r0,PIC
	bcfa eq,@1
	loda r3,SC
	loda r0,LATE
	stra r0,RES-1,r3
	loda r0,LOW
	stra r0,RES+3,r3
	lodi r0,105
	bsta un,wait
	bsta un,less
	loda r0,SC
	comi r0,4
	bcfa eq,scene
; the result
	bsta un,dark
	bsta un,sum
	lodi r0,5
	stra r0,SC
	bsta un,first
	lodi r3,8
@6:	loda r0,COLON-1,r3
	stra r0,$19A0-1,r3
	bdrx r3,@6
	bsta un,numbers
	bsta un,show
end:	bsta un,poll
	bctx un,end

; r0 tenths are over: take them off the count (nothing gets lost)
less:	strz r1
	loda r0,TK
	subz r1
	stra r0,TK
	retc un
; wait for tenth r0
wait:	strz r1
@1:	bsta un,poll
	lodz r1
	loda r3,TK
	comz r3			; r0 > r3: not yet
	bctx gt,@1
	retc un
; all black
dark:	lodi r0,$FF
	lodi r3,27
@1:	stra r0,PAL-1,r3
	bdrx r3,@1
	stra r0,$19F8
	lodi r0,$BF
	stra r0,$19F9
	lodi r0,$3F
	stra r0,$19FA
	stra r0,$19FB
	bcta un,poll
; the first picture of scene SC, still in the dark: its table and its signs
first:	loda r3,SC
	loda r0,*PTABH,r3
	stra r0,TAB
	loda r0,*PTABL,r3
	stra r0,TAB+1
	loda r0,*PHDH,r3
	stra r0,HD
	loda r0,*PHDL,r3
	stra r0,HD+1
	lodi r3,3
	loda r0,*HD,r3
	stra r0,KK
	bcta un,signs
; its colours and small figures
show:	lodi r3,6
@1:	loda r0,*HD,r3
	stra r0,$18F0-6,r3
	addi r3,1
	comi r3,14
	bcfx eq,@1
	lodi r3,8
@9:	loda r0,$18F0-2,r3
	adda r0,DOWN
	stra r0,$18F0-2,r3
	subi r3,2
	bcfx eq,@9
	bsta un,poll
@2:	loda r0,*HD,r3
	stra r0,$1980-14,r3
	addi r3,1
	comi r3,46
	bcfx eq,@2
	bsta un,poll
@3:	bsta un,poll		; until the blank begins
	loda r0,$18FF
	andi r0,15
	comi r0,13
	bctx lt,@3
	eorz r0
	strz r3
	loda r0,*HD,r3
	stra r0,$19F9
	lodi r3,1
	loda r0,*HD,r3
	stra r0,$19FA
	lodi r3,2
	loda r0,*HD,r3
	stra r0,$19FB
	bcta un,signs

; the signs that change: how far on (0: far, end or next part), which one
signs:	eorz r0
	stra r0,SEG
	lodi r0,$18
	stra r0,DST
	eorz r0
	stra r0,DST+1
	lodi r2,$FF
@1:	bsta un,poll
	bsta un,getn
	bcfx eq,@2
	bsta un,getn
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	strz r1
	bsta un,poll
	bsta un,getn
	iorz r1
	retc eq
	comi r0,1
	bctx eq,@5
	comi r0,2		; from the top again: rows whose colours change come last
	bctx eq,signs
@2:	addz r2
	strz r2
	bsta un,getn
	coma r0,KK
	bctx lt,@3
	suba r0,KK
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	adda r0,KK
	strz r1
	bsta un,poll
	bsta un,getn
	addz r1
@3:	strz r3
	bsta un,poll
	loda r0,*TAB,r3
	stra r0,*DST,r2
	adda r0,H0
	rrl r0
	stra r0,H0
	bctx un,@1
@5:	lodi r2,$FF		; next part: 1A00, then the colours of the rows
	loda r0,SEG
	bcfx eq,@6
	addi r0,1
	stra r0,SEG
	lodi r0,$1A
	stra r0,DST
	bctx un,@1
@6:	lodi r0,hi(PAL)
	stra r0,DST
	lodi r0,lo(PAL)
	stra r0,DST+1
	bctx un,@1

; the four small figures
sprites: bsta un,poll
	bsta un,getn
	retc eq
	stra r0,SEG		; which
	eorz r0
	stra r0,NOW
@1:	loda r0,SEG
	andi r0,8
	bctx eq,@4
	bsta un,poll
	bsta un,getn		; x
	strz r1
	loda r3,NOW
	rrl r3
	loda r0,$18F1,r3
	addz r1
	subi r0,8
	stra r0,$18F1,r3
	bsta un,poll
	bsta un,getn		; y
	strz r1
	loda r3,NOW
	rrl r3
	loda r0,$18F0,r3
	addz r1
	subi r0,8
	stra r0,$18F0,r3
	bsta un,poll
	bsta un,getn		; which rows
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	strz r1
	bsta un,poll
	bsta un,getn
	iorz r1
	strz r1
	loda r2,NOW
	rrl r2
	rrl r2
	rrl r2
@2:	bsta un,poll
	lodz r1
	bctx eq,@4
	andi r0,$80
	bctx eq,@3
	bsta un,getn
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	stra r0,NOW+1
	bsta un,poll
	bsta un,getn
	iora r0,NOW+1
	stra r0,$1980,r2
	adda r0,H1
	stra r0,H1
@3:	addi r2,1
	lodz r1
	andi r0,$7F
	rrl r0
	strz r1
	bctx un,@2
@4:	loda r0,NOW
	addi r0,1
	stra r0,NOW
	loda r0,SEG
	andi r0,7
	rrl r0
	stra r0,SEG
	bcfa eq,@1
	retc un

; half a byte of the stream to r0 (r3 is used)
getn:	loda r0,HF
	bctx eq,@2
	eorz r0
	stra r0,HF
	loda r3,PTR+1
	addi r3,1
	stra r3,PTR+1
	bcfx eq,@1
	loda r3,PTR
	addi r3,1
	stra r3,PTR
	andi r3,15
	bcfx eq,@1
	loda r3,BI		; next block of the cartridge
	addi r3,1
	stra r3,BI
	loda r0,BH,r3
	stra r0,PTR
	lodi r3,2
	stra r3,PTR+1
@1:	loda r0,NB
	andi r0,15
	bctx un,@3
@2:	lodi r0,1
	stra r0,HF
	loda r0,*PTR
	stra r0,NB
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
@3:	retc un
; the watch over the rows: a new row begun? then the colours for the next one
poll:	loda r0,$18FF
	ppsl $10
	comz r1
	bcfx eq,@1
	cpsl $10
	retc un
@1:	stra r3,$19F8		; at once: only the time of one row is left
	strz r1
	andi r0,15
	comi r0,13
	bcfx lt,@2
	loda r0,PAL,r2
	strz r3
	addi r2,1
	cpsl $10
	retc un
@2:	loda r0,PAL
	stra r0,$19F8
	comi r2,2		; the blank has begun: once a picture
	bctx eq,@9
	lodi r2,2
	loda r0,TA		; tenths of a second
	addi r0,10
	coma r0,HZ
	bctx lt,@3
	suba r0,HZ
	loda r3,TK
	addi r3,1
	stra r3,TK
@3:	stra r0,TA
	loda r0,NA		; notes, 12 a second
	addi r0,12
	coma r0,HZ
	bctx lt,@4
	suba r0,HZ
	stra r0,NA
	bsta un,note
	bctx un,@9
@4:	stra r0,NA
	comi r0,30
	bctx lt,@9
	loda r3,NOW2
	loda r0,*PSOFT,r3
	stra r0,$18FE
@9:	loda r3,PAL+1
	cpsl $10
	retc un
note:	loda r3,*MP
	stra r3,NOW2
	comi r3,LAST
	bctx eq,@1		; the tune is over
	loda r0,MP+1
	addi r0,1
	stra r0,MP+1
	bcfx eq,@1
	loda r0,MP
	addi r0,1
	stra r0,MP
@1:	loda r0,*PPIT,r3
	iori r0,$80
	stra r0,$18FD
	loda r0,*PLOUD,r3
	stra r0,$18FE
	retc un

; the number: everything that is on the screen at the end of a scene, and everything read
sum:	lodi r0,$18
	stra r0,DST
	eorz r0
	stra r0,DST+1
	lodi r2,208
	bsta un,@1
	lodi r0,$1A
	stra r0,DST
	lodi r2,208
	bsta un,@1
	lodi r0,$19
	stra r0,DST
	lodi r0,$80
	stra r0,DST+1
	lodi r2,32
	bsta un,@1
	loda r0,H0
	bsta un,@2
	loda r0,H1
	bctx un,@2
@1:	bsta un,poll
	subi r2,1
	loda r0,*DST,r2
	bsta un,@2
	lodz r2
	bcfx eq,@1
	retc un
@2:	strz r3
	loda r0,C0
	rrl r0
	eorz r3
	stra r0,C0
	adda r0,C0+1
	stra r0,C0+1
	loda r3,C0+2
	rrl r3
	eorz r3
	stra r0,C0+2
	adda r0,C0+3
	stra r0,C0+3
	retc un

; the numbers of the result page
numbers: lodi r2,3
@1:	bsta un,poll
	lodz r2
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	strz r1			; row
	lodi r0,100
	suba r0,RES,r2
	comi r0,100
	bcfx eq,@2
	lodi r0,$11
	stra r0,$1878,r1
	eorz r0
@2:	lodi r3,$10
@3:	comi r0,10
	bctx lt,@4
	subi r0,10
	addi r3,1
	bctx un,@3
@4:	addi r0,$10
	stra r0,$187B,r1
	lodi r0,$34
	stra r0,$187A,r1
	lodz r3
	stra r0,$1879,r1
	lodi r0,10
	suba r0,RES+4,r2
	comi r0,10
	bcfx eq,@5
	lodi r0,$11
	stra r0,$187E,r1
	eorz r0
@5:	addi r0,$10
	stra r0,$187F,r1
	subi r2,1
	comi r2,$FF
	bcfx eq,@1
	lodi r2,0		; the number, and is it right
	lodi r1,0
	stra r1,SEG
@6:	bsta un,poll
	loda r0,C0,r2
	coma r0,RIGHT,r2
	bctx eq,@7
	lodi r0,1
	stra r0,SEG
@7:	loda r0,C0,r2
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	bsta un,hex
	loda r0,C0,r2
	bsta un,hex
	addi r2,1
	comi r2,4
	bcfx eq,@6
	loda r0,SEG
	bctx eq,@8
	lodi r0,30
@8:	addi r0,30
	strz r3
	lodi r2,30
@10:	subi r3,1
	subi r2,1
	loda r0,WORDS,r3
	comi r2,15
	bctx lt,@11
	stra r0,$1A72,r2	; row 21
	bctx un,@10
@11:	stra r0,$1A71,r2	; row 20
	comi r2,0
	bcfx eq,@10
	retc un
hex:	andi r0,15
	addi r0,$10
	stra r0,$1A61,r1
	addi r1,1
	retc un
