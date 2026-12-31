; play.s : the show for the RCA Studio II (1802 and 1861). R1 interrupt, R2 free byte, R3 program, R4 draw, R5 wait, R6 to R7 and RA to RB work, R8.0 buzz, R9 clock, RC and RD the steps of the scene, RE how many, RF.0 until when
SCREEN	= 0x808		; 42 lines of 8 bytes, a black line before and two after it
ENDS	= 0x958
CK	= 0x970
	org 0x400
	dw begin
begin:	sex 3
	dis
	db 0x33
	ldi hi(int)	; the parts for interrupt, wait and draw are in one page
	phi 1
	phi 4
	phi 5
	ldi lo(int)
	plo 1
	ldi lo(draw)
	plo 4
	ldi lo(wait)
	plo 5
	ldi 9
	phi 2
	ldi 255
	plo 2
	sex 2
b1:	ldi 0		; all memory 0
	stxd
	ghi 2
	xri 7
	bnz b1
	plo 8
	plo 9
	phi 9
	plo F
	ldi 9
	phi 2
	ldi 250
	plo 2
	ldi hi(P0)
	phi 7
	ldi lo(P0)
	plo 7
	sep 4
	inp 1		; the picture chip on
	sex 3
	ret
	db 0x23
	ldi 120
	sep 5
	ldi 120
	sep 5
	ldi hi(SEQ)
	phi D
	ldi lo(SEQ)
	plo D
scene:	ldi hi(clear)
	phi A
	ldi lo(clear)
	plo A
	sep A		; black
	ldi 20
	sep 5
	lda D
	phi 7
	lda D
	plo 7
	sep 4
	ldi 10
	sep 5
	ghi D
	phi C
	glo D
	plo C
	ldi 75
	plo E
step:	ldi hi(SCREEN)	; the sums of every other byte of the picture that is seen
	phi A
	glo E
	ani 1
	adi lo(SCREEN)
	plo A
	ldi hi(CK)
	phi B
h1:	ldi lo(CK)
	plo B
	lda A
	inc A
	sex B
	add
	str B
	inc B
	add
	str B
	inc B
	add
	str B
	inc B
	add
	str B
	glo A
	ani 254
	xri lo(ENDS)
	bnz h1
	ghi A
	xri hi(ENDS)
	bnz h1
	sex 2
	ldi 8
	sep 5
	ldn D		; the next step; after the last one the first one again
	bnz s1
	ghi C
	phi D
	glo C
	plo D
s1:	lda D
	phi 7
	lda D
	plo 7
	sep 4
	glo E		; the rhythm of the riff
	ani 15
	adi lo(BEAT)
	plo B
	ldi hi(BEAT)
	phi B
	ldn B
	plo 8
	dec E
	glo E
	bnz step
s2:	lda D		; to the next scene
	bz s3
	inc D
	br s2
s3:	ldn D
	bnz scene
	br result
; ---- all black
cret:	sep 3
clear:	ldi hi(ENDS)
	phi B
	ldi lo(ENDS)
	plo B
c1:	dec B
	ldi 0
	str B
	glo B
	xri lo(SCREEN)
	bnz c1
	ghi B
	xri hi(SCREEN)
	bnz c1
	br cret
@@GAP
	org 0x500
; ---- the picture chip asks for 128 lines of 8 bytes: every line of the picture three times
back:	lda 2
	ret
int:	nop
	dec 2
	sav
	dec 2
	str 2
	inc 9
	sex 2
	ldi 8
	phi 0
	plo 0
	sex 2
int1:	glo 0
	sex 2
	sex 2
	dec 0
	plo 0
	sex 2
	dec 0
	plo 0
	bn1 int1
	glo 8		; the buzz: a very short beep after each picture
	bz back
	dec 8
	seq
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	req
	br back
; ---- wait until D pictures of the screen after the last time
wret:	sep 3
wait:	str 2
	glo F
	add
	plo F
w1:	glo F
	str 2
	glo 9
	sm
	shl
	bdf w1
	br wret
; ---- draw: R7 points at a picture (0, then for each line what differs from the line above: 8 bits which bytes, the bytes)
; or at changes (columns: how many + 128 if in the second half of the memory, place, exclusive or ... , 0)
dret:	sep 3
draw:	ldn 7
	bnz d5
	inc 7
	ldi 8
	phi A
	phi B
	plo A
	ldi 0
	plo B
d1:	lda 7
	plo 6
d2:	glo 6
	shl
	plo 6
	ldi 0
	bnf d3
	lda 7
d3:	sex B
	xor
	str A
	inc B
	inc A
	sex 2
	glo A
	ani 7
	bnz d2
	glo A
	xri lo(ENDS)
	bnz d1
	ghi A
	xri hi(ENDS)
	bnz d1
	br dret
d5:	lda 7
	bz dret
	plo 6
	shl
	ldi 8
	adci 0
	phi A
	glo 6
	ani 127
	plo 6
	lda 7
	plo A
d6:	lda 7
	sex A
	xor
	str A
	sex 2
	glo A
	adi 8
	plo A
	ghi A
	adci 0
	phi A
	dec 6
	glo 6
	bnz d6
	br d5
; ---- the result page
result:	ldi hi(clear)
	phi A
	ldi lo(clear)
	plo A
	sep A
	ldi 20
	sep 5
	ldi hi(P5)
	phi 7
	ldi lo(P5)
	plo 7
	sep 4
	ldi 9
	phi D
	ldi 8
	phi A
	ldi NUM
	plo A
	ldi lo(CK)+3
	plo D
r1:	ldn D		; 8 digits, two for each byte
	shr
	shr
	shr
	shr
r2:	phi 6
	ani 7		; two digits share 5 bytes: 0 to 7 the left halves
	str 2
	shl
	shl
	add
	adi lo(FONT)
	plo B
	ldi hi(FONT)
	phi B
	ldi 5
	plo 6
r3:	ghi 6
	ani 8
	bz r7
	lda B
	shl
	shl
	shl
	shl
	br r8
r7:	lda B
	ani 240
r8:	str A
	glo A
	adi 8
	plo A
	dec 6
	glo 6
	bnz r3
	glo A
	smi 39
	plo A
	shr
	bnf r4
	ldn D
	ani 15
	br r2
r4:	glo D
	dec D
	xri lo(CK)
	bnz r1
	ldi lo(CK)	; the right number? Then the word changes
	plo D
	ldi hi(EXPECT)
	phi B
	ldi lo(EXPECT)
	plo B
	sex D
	ldi 4
	plo 6
r5:	lda B
	xor
	bnz r6
	inc D
	dec 6
	glo 6
	bnz r5
	sex 2
	ldi hi(RIGHT)
	phi 7
	ldi lo(RIGHT)
	plo 7
	sep 4
r6:	br r6
