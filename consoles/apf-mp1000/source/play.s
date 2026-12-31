; play.s : the show for the APF MP1000 (6800 at 0.89 MHz, picture chip 6847). 14 KB: 6800 to 9FFF
PIAA	= 0x2001
VID	= 0x2002
CB	= 0x2003		; bit 7: the television has begun a new picture; bit 3: the speaker
SCR	= 0x200
TOP	= 0x1FF		; the list of changes grows down from here (and is the stack)
	org 0
tick:	ds 1
due:	ds 1
left:	ds 1
late:	ds 1
n:	ds 1
bits:	ds 1
ptr:	ds 2
pos:	ds 2
tmp:	ds 2
sym:	ds 2
last:	ds 1
gap:	ds 1
direct:	ds 1
s0:	ds 1
s1:	ds 1
s2:	ds 1
s3:	ds 1
t3:	ds 1
col:	ds 2
note:	ds 2
beat:	ds 1
nt:	ds 1
per:	ds 1
wid:	ds 1
stop:	ds 1
vp:	ds 2
voice:	ds 1
row:	ds 2
RING	= 0x40		; for every column: the newest sign in this picture, and in which row
RINGR	= 0x60		; the low half of its place
	org ORG
code:
begin:	sei
	lds #TOP
	ldx #0
b1:	clr 0,x
	inx
	cpx #0x200
	bne b1
	ldaa #0x38	; the port of the picture gives out
	staa PIAA
	staa CB
	ldaa #0xFF
	staa VID
	ldaa #0x3C
	staa PIAA
	ldaa #0x36
	staa CB
	clr VID
	ldx #STREAM
	stx ptr
	ldaa #0x80
	staa bits
	ldaa #hi(SYMA)
	staa sym
	ldx #RIFF
	stx note
	ldx #VOICE
	stx vp
	bsr clear
	inc direct
	jsr decode	; the title
	ldaa #114
	bsr until
	ldaa #114
	bsr until
	ldaa #4
scene:	staa left
	bsr clear	; 30 pictures of the television without a picture; the new one is drawn at the end
	ldaa #6
	staa n
	ldaa #2
dark:	psha
	jsr play
	bsr next
	pula
	deca
	bne dark
	inc direct
	jsr decode
	ldaa #18
	bsr until
	ldaa #100
	staa n
step:	jsr play
	jsr sum
	dec n
	beq done
	jsr decode
	bsr next
	jsr apply
	bra step
done:	bsr next
	ldaa left
	deca
	bne scene
	jmp result
; the next step: 6 pictures of the television after the last one
next:	ldaa #6
until:	adda due
	staa due
	suba tick
	beq u0
	bpl u1		; in time?
	inc late
u0:	rts
u1:	bsr vb
	ldaa tick
	cmpa due
	bne u1
	rts
vb:	tst CB
	bpl vb1
	ldaa VID
	inc tick
vb1:	rts
clear:	ldx #SCR
	ldaa #0x80
c1:	staa 0,x
	staa 1,x
	staa 2,x
	staa 3,x
	inx
	inx
	inx
	inx
	cpx #SCR+512
	bne c1
	bra vb
; ---- the numbers of the picture that is seen
sum:	ldx #SCR
	ldaa s1
	ldab s0
m1:	addb 0,x
	aba
	addb 1,x
	aba
	addb 2,x
	aba
	addb 3,x
	aba
	addb 4,x
	aba
	addb 5,x
	aba
	addb 6,x
	aba
	addb 7,x
	aba
	addb 8,x
	aba
	addb 9,x
	aba
	addb 10,x
	aba
	addb 11,x
	aba
	addb 12,x
	aba
	addb 13,x
	aba
	addb 14,x
	aba
	addb 15,x
	aba
	stab s0
	staa t3
	adda s2
	staa s2
	adda s3
	staa s3
	tst CB
	bpl m2
	ldaa VID
	inc tick
m2:	ldaa t3
	stx tmp
	ldab tmp+1
	addb #16
	bne m3
	inc tmp
m3:	stab tmp+1
	ldx tmp
	ldab s0
	cpx #SCR+512
	bne m1
	staa s1
	rts
; ---- the list of changes -> the picture, while the television goes back to the top
apply:	pula		; the way back
	pulb
	staa tmp
	stab tmp+1
	ldaa gap
	beq a2
a1:	pula
	pulb
	staa pos
	stab pos+1
	ldx pos
	pula
	staa 0,x
	dec gap
	bne a1
a2:	ldx tmp
	jmp 0,x
; ---- the next picture out of the stream: a list on the stack, or (direct) at once on the screen
decode:	pula
	staa row
	pula
	staa row+1
	ldx #SCR-1
	stx pos
	clr gap
	clr col
d1:	tst CB
	bpl d2
	ldaa VID
	inc tick
d2:	clrb		; B: how far
d3:	ldx #LENA
	bsr huff
	adda #lo(SYMA)
	staa sym+1
	ldx sym
	ldaa 0,x
	beq dend
	cmpa #33
	bne d4
	addb #32
	bcc d3
	inc pos
	bra d3
d4:	aba
	staa tmp
	bcc d5
	inc pos
d5:	adda pos+1
	staa pos+1
	bcc d6
	inc pos
d6:	ldx #LENB
	bsr huff
	adda #lo(SYMB)
	staa sym+1
	ldx sym
	ldaa 0,x
	ldx pos
	suba #0x78
	cmpa #5
	bcc lit
	tsta		; as a neighbour
	bne k1
	ldab tmp	; left: the change before, or what is there
	decb
	beq klast
	dex
	ldaa 0,x
	bra put
k1:	deca
	beq kup
	deca
	bne k3
	ldaa 1,x	; right
	bra put
k3:	deca
	bne klast
	ldaa 32,x	; below
	bra put
klast:	ldaa last
	bra put
kup:	ldab pos+1	; above: is the newest sign of this column the one of the row above?
	andb #31
	stab col+1
	ldx col
	ldab pos+1
	subb #32
	cmpb RINGR,x
	bne ku1
	ldaa RING,x
	bra put
ku1:	ldaa pos	; no: what is there
	ldab pos+1
	subb #32
	sbca #0
	staa col
	stab col+1
	ldx col
	ldaa 0,x
	clr col
	bra put
lit:	adda #0x78
put:	staa last
	ldab pos+1
	andb #31
	stab col+1
	ldx col
	staa RING,x
	ldab pos+1
	stab RINGR,x
	ldab direct
	bne pd
	psha
	ldaa pos+1
	psha
	ldaa pos
	psha
	inc gap
	jmp d1
pd:	ldx pos
	staa 0,x
	jmp d1
dend:	clr direct
	ldx row
	jmp 0,x
; ---- one code: X points at how many codes there are of every length, 16 bytes behind it at their sums -> A its number
huff:	clra
h1:	asl bits
	beq h3
h2:	rola
	suba 0,x
	bcs h4
	inx
	bra h1
h4:	adda 16,x
	rts
h3:	stx tmp2
	stab tb
	ldx ptr
	ldab 0,x
	inx
	cpx #0x8000	; the start of the cartridge lies in the middle
	bne h5
	ldx #0x8004
h5:	stx ptr
	ldx tmp2
	sec
	rolb
	stab bits
	ldab tb
	bra h2
; ---- the riff: half of every step
play:	ldx note
	ldaa left	; the third scene: the voice
	cmpa #2
	bne p1
	ldx vp
	ldab 0,x
	inx
	stx vp
	ldx note
	stab voice
	beq p1
	bsr adv
	ldaa #3		; the voice is low: the pause three times
	staa nt
	ldab voice
	ldaa #WV
	bra p4
p1:	ldab beat
	cmpb #14	; the end of the note is silent
	bcs p2
	bsr adv
	rts
p2:	ldaa #1
	staa nt
	ldaa #W1
	cmpb #6
	ldab 0,x
	bcs p3
	ldaa #W2	; softer: a shorter beep and a longer pause, so that the note stays the same
	addb #(W1-W2)*3/8
p3:
	psha
	bsr adv
	pula
p4:	staa wid	; B: length of the low part, A: of the beep
	stab per
	ldaa due
	adda #3
	staa stop
t1:	ldaa #0x3E
	staa CB
	ldab wid
t2:	decb
	bne t2
	ldaa #0x36
	staa CB
	ldaa nt
t5:	ldab per
t4:	nop
	nop
	nop
	nop
	nop
	decb
	bne t4
	deca
	bne t5
	tst CB
	bpl t1
	ldaa VID
	inc tick
	ldaa tick
	suba stop
	bmi t1
	rts
adv:	ldaa beat	; a note lasts 20 pictures of the television, a step 6
	adda #6
	cmpa #20
	bcs v1
	suba #20
	inx
	cpx #RIFF+32
	bne v0
	ldx #RIFF
v0:	stx note
v1:	staa beat
	rts
tmp2	= 0x3C
tb	= 0x3E
; ---- the result page
result:	jsr clear
	ldaa #12
	jsr until
	inc direct
	jsr decode
	ldx #s3
	stx tmp
	ldx #NUMAT
	stx col
r1:	ldx tmp		; 8 digits, two for each byte
	ldaa 0,x
	lsra
	lsra
	lsra
	lsra
	bsr digit
	ldx tmp
	ldaa 0,x
	anda #15
	bsr digit
	ldx tmp
	dex
	stx tmp
	cpx #s0-1
	bne r1
	ldaa late	; how many pictures were late
	ldab #0x70
r2:	incb
	suba #10
	bcc r2
	adda #0x7A
	decb
	stab LATEAT
	staa LATEAT+1
	ldaa s3
	cmpa #lo(NUM>>24)
	bne wrong
	ldaa s2
	cmpa #lo(NUM>>16)
	bne wrong
	ldx s0
	cpx #((NUM&255)<<8|(NUM>>8&255))
	bne wrong
r9:	bra r9
wrong:	inc direct
	jsr decode
	bra r9
digit:	staa t3		; 6 signs for each digit
	asla
	adda t3
	asla
	adda #lo(DIGITS)
	staa row+1
	ldaa #hi(DIGITS)
	adca #0
	staa row
	bsr two
	bsr two
	bsr two
	ldaa col+1
	suba #94
	staa col+1
	bcc g1
	dec col
g1:	rts
two:	ldx row
	ldaa 0,x
	ldab 1,x
	inx
	inx
	stx row
	ldx col
	staa 0,x
	stab 1,x
	ldaa col+1
	adda #32
	staa col+1
	bcc w1
	inc col
w1:	rts
