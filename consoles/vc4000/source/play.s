; play.s: the player for the VC 4000. 2650. Bank 0: the work; bank 1: the picture (r1: 1 for a machine of 50 pictures a second)
S0 = $1800		; four figures by 50 rows
S1 = S0+50
S2 = S0+100
S3 = S0+150
BGT = S0+200		; colors of the ground, of figures 1 and 2, of 3 and 4
C1T = S0+250
C2T = $192C
V = $1980
PTR = V
HF = V+2
NB = V+3
SUM = V+4
TK = V+5
TA = V+6
NA = V+7
HZ = V+8
NC = V+9
LASTS = V+11
DUE = V+12
SC = V+13
PIC = V+14
LOW = V+15
LS = V+16
LP = V+17
DIR = V+18
STEPN = V+19
CNT = V+20
BUD = V+21
TMP = V+22
C0 = V+24
RES = V+28
LN = V+33
TX = V+34
GPOS = V+36
TI = V+37
SIDE = V+38
ODD = V+39
TMP2 = V+40
TMP3 = V+41
	org 0
	bcta un,start
PAD:	brnx r1,PAD2		; fills a row time
	nop
	nop
PADR:	retc un
PAD2:	nop
	nop
	nop
	nop
	nop
	retc un
start:	lodi r0,$20
	spsu
	lodi r0,$02
	lpsl
	eorz r0
	lodi r3,0
@1:	stra r0,V,r3
	stra r0,S0,r3
	stra r0,$1F00,r3
	addi r3,1
	bcfx eq,@1
	lodi r0,$04
	stra r0,$1E80
	lodi r0,$AA
	stra r0,$1FC0
	stra r0,$1FC8
	stra r0,$1FC9
	bsta un,black
	lodi r3,5
	lodi r0,$FF
@2:	stra r0,$1FA8-1,r3
	bdrx r3,@2
	stra r0,$1F0D
	stra r0,$1F1D
	stra r0,$1F2D
	stra r0,$1F4D
	lodi r0,30
	stra r0,$1F0A
	stra r0,$1F0B
	lodi r0,62
	stra r0,$1F1A
	stra r0,$1F1B
	lodi r0,94
	stra r0,$1F2A
	stra r0,$1F2B
	lodi r0,126
	stra r0,$1F4A
	stra r0,$1F4B
; how long is a picture: MAME has 53 a second, the console 50
	bsta un,edge
	eorz r0
	strz r1
	strz r2
@3:	addi r1,1
	bcfx eq,@4
	addi r2,1
@4:	tpsu $80
	bctx eq,@3
@5:	addi r1,1
	bcfx eq,@6
	addi r2,1
@6:	tpsu $80
	bcfx eq,@5
	lodi r0,53
	comi r2,2
	bctx lt,@7
	lodi r0,50
@7:	stra r0,HZ
	lodi r3,18
	ppsl $10
	lodi r1,0
	cpsl $10
	comi r0,50
	bcfx eq,@8
	lodi r3,19
	ppsl $10
	lodi r1,1
	cpsl $10
@8:	stra r3,$1F0C
	stra r3,$1F1C
	stra r3,$1F2C
	stra r3,$1F4C
	eorz r0
	stra r0,TK
	stra r0,TA
	stra r0,NA
; the title, 40 tenths
	bsta un,still
	lodi r2,0
	lodi r1,4
	bsta un,words
	bsta un,ring
	lodi r0,40
	bsta un,until
	bsta un,less
; the scenes: 5 tenths dark, 100 pictures to and fro
scene:	bsta un,black
	bsta un,sum
	loda r0,SC
	addi r0,1
	stra r0,SC
	bsta un,still
	eorz r0
	stra r0,LOW
	stra r0,LS
	stra r0,DIR
	stra r0,STEPN
	lodi r0,5
	stra r0,DUE
@1:	bsta un,dpoll
	loda r0,TK
	comi r0,5
	bctx lt,@1
	bsta un,ring
	lodi r0,99
	stra r0,PIC
@2:	loda r0,DUE
	addi r0,1
	stra r0,DUE
	coma r0,TK
	bcfx lt,@3		; due before now: late
	loda r0,LS
	addi r0,1
	stra r0,LS
	coma r0,LOW
	bcfx gt,@3
	stra r0,LOW
@3:	loda r0,DUE
	bsta un,until
	bsta un,film
	loda r3,PIC
	subi r3,1
	stra r3,PIC
	lodz r3
@4:	subi r0,10
	bctx gt,@4
	bcfx eq,@5
	stra r0,LS		; a new second
@5:	loda r3,PIC
	bcfx eq,@2
	loda r3,SC
	loda r0,LOW
	stra r0,RES-1,r3
	lodi r0,105
	bsta un,until
	bsta un,less
	loda r0,SC
	comi r0,4
	bcfa eq,scene
; the result
	bsta un,black
	bsta un,sum
	lodi r0,5
	stra r0,SC
	bsta un,still
	lodi r2,4
	lodi r1,7
	bsta un,words
	eorz r0
	stra r0,TMP
	stra r0,CNT
	stra r0,SIDE
	lodi r0,32
	stra r0,GPOS
	stra r0,LN
@6:	loda r3,CNT		; the number, and is it right
	loda r0,C0,r3
	coma r0,RIGHT,r3
	bctx eq,@7
	lodi r0,1
	stra r0,TMP
@7:	loda r0,C0,r3
	bsta un,pair
	loda r3,CNT
	addi r3,1
	stra r3,CNT
	comi r3,4
	bcfx eq,@6
	loda r2,TMP
	addi r2,11
	lodi r1,1
	bsta un,words
	lodi r3,3		; pictures a second: the fewest
@10:	stra r3,CNT
	loda r0,CNT
	rrl r0
	addz r3
	rrl r0			; row 6 times the number
	addi r0,150
	stra r0,GPOS
	lodi r0,10
	suba r0,RES,r3
	comi r0,10
	bcfx eq,@11
	lodi r0,1
	bsta un,sign
	eorz r0
	bctx un,@12
@11:	stra r0,TMP
	lodi r0,16
	bsta un,sign
	loda r0,TMP
@12:	bsta un,sign
	loda r3,CNT
	subi r3,1
	comi r3,$FF
	bcfx eq,@10
	bsta un,ring
end:	bsta un,frame
	bctx un,end

; r0 tenths are over
less:	strz r1
	loda r0,TK
	subz r1
	stra r0,TK
	retc un
; shows the picture until tenth r0
until:	stra r0,LN
@1:	bsta un,frame
	loda r0,LN
	coma r0,TK
	bctx gt,@1
	loda r0,LN
	retc un
black:	lodi r0,$08
	stra r0,$1FC6
	lodi r0,$3F
	stra r0,$1FC1
	stra r0,$1FC2
	retc un

; the step of the picture. PTR stands behind the last one
film:	loda r3,SC		; which length
	lodi r0,1-LENG
@1:	addi r0,LENG
	bdrx r3,@1
	subi r0,1
	loda r3,DIR
	bcfx eq,@2
	adda r0,STEPN		; forward
	strz r3
	stra r3,TX
	bsta un,apply
	loda r0,STEPN
	addi r0,1
	stra r0,STEPN
	comi r0,LENG
	bcfx eq,@9
	stra r0,DIR
	retc un
@2:	loda r3,STEPN		; back
	subi r3,1
	stra r3,STEPN
	addz r3
	stra r0,TX
	strz r3
	bsta un,back
	bsta un,apply
	loda r3,TX
	bsta un,back
	loda r0,STEPN
	bcfx eq,@9
	stra r0,DIR
@9:	retc un
back:	eorz r0
	stra r0,HF
	loda r0,PTR+1
	coma r0,LENS,r3
	bcfx lt,@1
	loda r2,PTR
	subi r2,1
	stra r2,PTR
@1:	suba r0,LENS,r3
	stra r0,PTR+1
	retc un
; so many squares change
apply:	eorz r0
	stra r0,HF
	bsta un,getb
	retc eq
	stra r0,CNT
	lodi r2,$FF		; place
	lodi r0,WORK
	stra r0,BUD
@1:	bsta un,getn
	bcfx eq,@2
	addi r2,15
	bctx un,@1
@2:	addz r2
	strz r2
	bsta un,getn
	comi r0,KK
	bctx lt,@3
	subi r0,KK
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	addi r0,KK
	strz r1
	bsta un,getn
	addz r1
@3:	strz r3
	loda r0,ALPH,r3
	eora r0,S0,r2
	stra r0,S0,r2
	loda r3,CNT
	subi r3,1
	stra r3,CNT
	bctx eq,whole
	tpsu $80		; once the blank has begun only a little more
	bcfx eq,@1
	loda r3,BUD
	subi r3,1
	stra r3,BUD
	bcfx eq,@1
	bsta un,frame
	lodi r0,WORK
	stra r0,BUD
	bctx un,@1
getb:	bsta un,getn
	rrl r0
	rrl r0
	rrl r0
	rrl r0
	strz r1
	bsta un,getn
	iorz r1
	retc un
; half a byte of the stream to r0; r3 is used
getn:	loda r0,HF
	bcfx eq,@1
	lodi r0,1
	stra r0,HF
	loda r0,*PTR
	stra r0,NB
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	retc un
@1:	eorz r0
	stra r0,HF
	bsta un,step2
	loda r0,NB
	andi r0,15
	retc un
step2:	loda r3,PTR+1
	addi r3,1
	stra r3,PTR+1
	bcfx eq,@1
	loda r3,PTR
	addi r3,1
	stra r3,PTR
@1:	retc un

; the standing picture of scene SC, in the dark: 350 bytes in runs, then the ground
still:	loda r3,SC
	loda r0,ATH,r3
	stra r0,PTR
	loda r0,ATL,r3
	stra r0,PTR+1
	eorz r0
	stra r0,HF
	stra r0,TX+1
	lodi r0,hi(S0)
	stra r0,TX
	lodi r2,0
@1:	bsta un,getn		; how many
	stra r0,CNT
	bsta un,getb
	strz r1
@2:	lodz r1
	stra r0,*TX,r2
	addi r2,1
	bcfx eq,@3
	loda r0,TX
	addi r0,1
	stra r0,TX
@3:	loda r0,CNT
	subi r0,1
	stra r0,CNT
	bcfx eq,@2
	bsta un,dpoll
	loda r0,TX
	comi r0,hi(S0)
	bctx eq,@1
	comi r2,94
	bcfx eq,@1
	lodi r2,0
@4:	bsta un,getb
	stra r0,$1F80,r2
	stra r0,$1F82,r2
	bsta un,getb
	stra r0,$1F81,r2
	stra r0,$1F83,r2
	addi r2,4
	comi r2,40
	bcfx eq,@4
; what follows begins with a whole byte
whole:	loda r0,HF
	retc eq
	eorz r0
	stra r0,HF
	bctx un,step2

; words: LP first line of the list, LN how many
words:	stra r2,LP
	stra r1,LN
@1:	loda r3,LP
	loda r0,TY,r3
	stra r0,GPOS
	lodz r3
	rrl r0
	rrl r0
	rrl r0
	stra r0,TI		; first letter
	eorz r0
	stra r0,SIDE
@2:	bsta un,dpoll
	loda r3,TI
	loda r0,TEXT,r3
	addi r3,1
	stra r3,TI
	bsta un,sign
	loda r0,TI
	andi r0,7
	bcfx eq,@2
	loda r0,LP
	addi r0,1
	stra r0,LP
	loda r0,LN
	subi r0,1
	stra r0,LN
	bcfx eq,@1
	retc un
; the two halves of r0 as signs
pair:	stra r0,TMP2
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,15
	bsta un,sign
	loda r0,TMP2
	andi r0,15
; sign r0 at GPOS, left or right half; then on to the next place
sign:	strz r3
	andi r0,1
	stra r0,ODD
	lodz r3
	rrr r0
	andi r0,$7F
	strz r1
	rrl r0
	rrl r0
	addz r1
	strz r3
	loda r1,GPOS
	lodi r2,5
@1:	loda r0,ODD
	bctx eq,@2
	loda r0,FONT,r3
	andi r0,7
	bctx un,@3
@2:	loda r0,FONT,r3
	rrr r0
	rrr r0
	rrr r0
	rrr r0
	andi r0,7
@3:	stra r0,TMP3
	loda r0,SIDE
	bctx eq,@4
	loda r0,TMP3
	rrl r0
	bctx un,@5
@4:	loda r0,TMP3
	rrr r0
	rrr r0
	rrr r0
@5:	iora r0,S0,r1
	stra r0,S0,r1
	addi r3,1
	addi r1,1
	bdrx r2,@1
	loda r0,SIDE
	eori r0,1
	stra r0,SIDE
	retc gt
	loda r0,GPOS
	addi r0,50
	stra r0,GPOS
	retc un

; the number: the picture memory at the end of a scene
sum:	lodi r2,0
@1:	bsta un,dpoll
	loda r0,S0,r2
	strz r3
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
	addi r2,1
	bcfx eq,@1
	retc un

; waits until the blank begins
edge:	tpsu $80
	bctx eq,edge
@1:	tpsu $80
	bcfx eq,@1
	retc un
; the clock: counts the blank between two pictures once. r0 and r3 are used
dpoll:	tpsu $80
	bctx eq,@1
	eorz r0
	stra r0,LASTS
	retc un
@1:	loda r0,LASTS
	retc gt
	lodi r0,1
	stra r0,LASTS
	loda r0,TA		; tenths
	addi r0,10
	coma r0,HZ
	bctx lt,@2
	suba r0,HZ
	loda r3,TK
	addi r3,1
	stra r3,TK
@2:	stra r0,TA
	loda r0,NA		; notes, 12 a second
	addi r0,12
	coma r0,HZ
	bctx lt,@3
	suba r0,HZ
	stra r0,NA
	bctx un,note
@3:	stra r0,NA
	retc un
note:	loda r3,NC
	addi r3,1
	stra r3,NC
	bcfx eq,@1
	loda r0,NC+1
	addi r0,1
	stra r0,NC+1
@1:	loda r0,NC+1
	comi r0,2
	bcfx eq,@2
	comi r3,88
	bctx lt,@2
	bctx un,@8		; the tune is over
@2:	lodz r3
	andi r0,$7C
	rrr r0
	rrr r0
	strz r3
	loda r0,NOTE,r3
	strz r3
	loda r0,NC
	andi r0,3
	comi r0,3
	bctx eq,@8
	comi r0,2
	bctx eq,@5
	comi r0,1
	bcfx eq,@7
	loda r0,SC		; the stage: only the beat
	comi r0,3
	bctx eq,@8
	bctx un,@7
@5:	loda r0,SC
	comi r0,3
	bctx eq,@6
	lodz r3			; an octave up
	rrr r0
	andi r0,$7F
	strz r3
	bctx un,@7
@6:	loda r0,NC		; a fart now and then
	andi r0,12
	bcfx eq,@8
	lodi r3,125
@7:	stra r3,$1FC7
	retc un
@8:	eorz r0
	stra r0,$1FC7
	retc un

; one picture: the colors of each row in time, the squares of the row nine rows further down
frame:	ppsl $10
@1:	bsta un,dpoll
	loda r0,LASTS
	bctx eq,@1
@2:	tpsu $80
	bctx eq,@2
	eorz r0
	stra r0,LASTS
	lodi r3,DELAY
@3:	bdrx r3,@3
	lodz r1
	bctx eq,@4
	lodi r3,DELAY5
@6:	bdrx r3,@6
@4:	lodi r3,0
loop:
;;SHOW
	brnx r1,@5		; 13 or 19 cycles: a round is as long as 40 lines
	nop
	nop
	cpsl 0
	bctx un,@7
@5:	bsta un,PADR
	bsta un,PADR
	nop
	nop
@7:	addi r3,10
	comi r3,50
	bcfx eq,loop
	cpsl $10
	bsta un,black
; the first nine rows wait in the figures
ring:	lodi r3,9
@1:	loda r0,S0-1,r3
	stra r0,$1F00-1,r3
	loda r0,S1-1,r3
	stra r0,$1F10-1,r3
	loda r0,S2-1,r3
	stra r0,$1F20-1,r3
	loda r0,S3-1,r3
	stra r0,$1F40-1,r3
	bdrx r3,@1
	retc un
