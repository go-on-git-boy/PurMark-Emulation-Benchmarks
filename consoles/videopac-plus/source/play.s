; play.s : the PurMark show for the Philips Videopac+ G7400, on a cartridge of eight parts of 3 KB. Part 0 (P1 bit 0 is 1) holds this program, parts 1 to 7 only data.
; The last 12 bytes of every page of every part are the same small copier, and the first 24 bytes of every part take an interrupt in any part.
; P1: $9F the second picture chip, $AF the console memory, $B7 the first picture chip (bit 0: 0 while a data part is on)
; own memory
sfl	= 32		; 1: the four figures of the first picture chip move
acc	= 33		; the length of a note
dpage	= 34		; where the data are read: part and page
doff	= 35
part	= 36		; the part that is on now
px	= 37		; the next cell
py	= 38
h0	= 39		; the number that shows whether everything was the same, 4 bytes
scn	= 43
tick	= 44		; pictures of this scene
goal	= 45		; when the next picture is due
mus	= 46		; bit 0: music, bit 1: the microphone own voice
kind	= 47		; 0x80 or 0: which own signs
nshape	= 48
rowa	= 49		; the last two rows of a sign
rowb	= 50
stp	= 51
buf	= 52		; to 63
clock	= 31		; r7 of the interrupt: 50 a second
; memory of the console
xtr	= 0		; three moving parts: place in the list, pictures to wait
worst	= 8		; four scenes: the longest 25 pictures, in 50ths
from1	= 12
cnt	= 13
xspr	= 16		; the middle of the way of the four figures: y, x
	org $400
	jmp start
	jmp irq
	retr
	nop
	nop
	nop
	jmp start
; ---- an interrupt can come while another part is on
irq:	sel rb1
	mov r3,a
	in a,p1
	mov r2,a
	orl p1,#$31
	anl p1,#$F7
	jmp irq2x
irqend:	outl p1,a
	mov a,r3
	retr
start:	sel mb1
	jmp boot
; ---- reading: get gives the next byte; r5 mixes all of them
get:	mov a,r1
	jb6 fill
	mov a,@r1
	xrl a,r5
	rr a
	mov r5,a
	mov a,@r1
	inc r1
	ret
fill:	mov r0,#doff
	mov a,@r0
	mov r6,a
	xrl a,#240
	jnz @1
	mov r0,#dpage		; the next page
	mov a,@r0
	inc a
	mov @r0,a
	anl a,#15
	mov r6,#0
	xrl a,#12
	jnz @1
	mov a,@r0		; the next part
	add a,#4
	mov @r0,a
	mov r6,#24
@1:	mov r0,#doff
	mov a,r6
	add a,#12
	mov @r0,a
	mov r0,#dpage		; is this part on?
	mov a,@r0
	swap a
	anl a,#7
	mov r7,a
	mov r0,#part
	xrl a,@r0
	jz @2
	mov a,r7
	mov @r0,a
	cpl a
	anl a,#7
	mov r7,a
	in a,p1
	mov r1,a
	orl p1,#$28
	anl p1,#$AF
	mov r0,#$80
	mov a,r7
	movx @r0,a
	mov a,r1
	outl p1,a
@2:	mov r1,#buf
	mov r7,#12
	mov r0,#dpage
	mov a,@r0
	call copy
	sel mb0
	mov r1,#buf
	jmp get
; ---- orders for the second picture chip: a the value, r7 the order
vp:	mov r0,#2
	movx @r0,a
	inc r0
	mov a,r7
	movx @r0,a
	ret
; a cell: r2 colours, r3 sign
out:	mov r0,#0
	mov a,r2
	movx @r0,a
	inc r0
	mov a,r3
	movx @r0,a
busy:	mov r0,#6
@1:	movx a,@r0
	jb7 @1
	ret
setpos:	mov r7,#$40
	mov r0,#px
	mov a,@r0
	call vp
	mov r7,#$20
	mov r0,#py
	mov a,@r0
	jnz @1
	mov a,#32
@1:	dec a
	jmp vp
; r4 cells further
adv:	mov r0,#px
	mov a,@r0
	add a,r4
@1:	mov @r0,a
	add a,#216
	jnc @2
	mov r0,#py
	inc @r0
	mov r0,#px
	jmp @1
@2:	ret
	org $500
; ---- where to read: a is a place in the list of places
seek:	mov r3,a
	call tget
	mov r0,#dpage
	mov @r0,a
	inc r3
	mov a,r3
	call tget
	mov r0,#doff
	mov @r0,a
	mov r1,#64
	inc r3
	mov a,r3
	call tget
	mov r4,a
@1:	jz @2			; so many bytes belong to the one before
	mov a,r5
	mov r2,a
	call get
	mov a,r2
	mov r5,a
	dec r4
	mov a,r4
	jmp @1
@2:	ret
; ---- one drawing or one move: a list of runs
block:	mov r0,#px
	mov @r0,#0
	inc r0
	mov @r0,#0
	call setpos
bl1:	call get
	jz @9
	mov r3,a
	anl a,#63
	mov r4,a
	mov a,r3
	jb7 @2
	jb6 @1
	call adv		; leave some
	call setpos
	jmp bl1
@1:	call adv
@3:	call get
	mov r3,a
	call out
	djnz r4,@3
	jmp bl1
@2:	jb6 @4
	call adv
	call get
	mov r2,a
	jmp @3
@4:	mov r0,#stp		; the same again, or every time one higher
	mov @r0,#0
	jb5 @5
	jmp @6
@5:	inc @r0
@6:	mov a,r4
	anl a,#31
	mov r4,a
	call adv
	call get
	mov r2,a
	call get
	mov r3,a
@7:	call out
	mov r0,#stp
	mov a,r3
	add a,@r0
	mov r3,a
	djnz r4,@7
	jmp bl1
@9:	ret
; ---- the own signs of a scene
signs:	mov r0,#kind
	mov @r0,#$80
sg0:	call get
	mov r0,#nshape
	mov @r0,a
	mov r3,#$A0
	jz sg9
sg1:	mov a,#$40		; put it into the last cell, which stays there
	mov r7,#$80
	call vp
	mov r0,#kind
	mov a,@r0
	mov r2,a
	call out
	mov a,#$80		; and write its ten rows
	mov r7,#$80
	call vp
	call get
	mov r2,a
	call get
	mov r0,#rowa
	mov @r0,a
	call row
	call get
	mov r0,#rowb
	mov @r0,a
	call row
	mov r4,#8
sg2:	mov a,r2
	rrc a
	mov r2,a
	jc sg3
	mov r0,#rowa		; as two rows above
	mov a,@r0
	jmp sg4
sg3:	call get
sg4:	mov r0,#rowb
	xch a,@r0
	mov r0,#rowa
	mov @r0,a
	mov r0,#rowb
	mov a,@r0
	call row
	djnz r4,sg2
	inc r3
	mov r0,#nshape
	mov a,@r0
	dec a
	mov @r0,a
	jnz sg1
sg9:	mov r0,#kind
	mov a,@r0
	mov @r0,#0
	jnz sg0
	mov r7,#$80
	jmp vp			; back to cell after cell
row:	mov r0,#0
	movx @r0,a
	inc r0
	movx @r0,a
	jmp busy
	org $B00
; ---- load what the list says at place a; the picture stays dark
load:	mov r3,a
	mov a,#$40
	mov r7,#$A0
	call vp
	clr a
	mov r7,#$C0
	call vp
	mov r0,#px
	mov @r0,#39
	inc r0
	mov @r0,#24
	call setpos
	mov a,r3
	call seek
	call get		; which colours are bright
	movd p5,a
	swap a
	movd p4,a
	mov a,#15
	movd p6,a
	mov a,#14
	movd p7,a
	call signs
	call block
	ret
show:	mov a,#$49
	mov r7,#$A0
	call vp
	ret
; ---- the first picture chip: r0 where, a what
vput:	orl p1,#$20
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
	anl p1,#$DF
	ret
xget:	orl p1,#$20
	anl p1,#$EF
	movx a,@r0
	orl p1,#$10
	anl p1,#$DF
	ret
xput:	orl p1,#$20
	anl p1,#$EF
	movx @r0,a
	orl p1,#$10
	anl p1,#$DF
	ret
; wait for the time goal
wait:	mov r0,#clock
	mov a,@r0
	mov r0,#goal
	cpl a
	add a,@r0
	cpl a			; now minus goal
	jb7 wait
	ret
later:	mov r0,#goal		; goal + a
	add a,@r0
	mov @r0,a
	ret
; mix a into the number
sum:	mov r0,#h0
	xch a,@r0
	rl a
	xrl a,@r0
	mov @r0,a
	inc r0
	add a,@r0
	mov @r0,a
	inc r0
	xch a,@r0
	rl a
	xrl a,@r0
	mov @r0,a
	inc r0
	add a,@r0
	mov @r0,a
	ret
; ---- start
boot:	dis i
	dis tcnti
	mov a,#$9F
	outl p1,a
	sel rb1
	mov r7,#0
	mov r6,#255
	mov r5,#0
	sel rb0
	mov r5,#0
	mov r0,#32
@1:	mov @r0,#0
	inc r0
	mov a,r0
	xrl a,#52
	jnz @1
	mov r0,#acc
	mov @r0,#49
	clr a
	mov r0,#$A0
	call vput
	mov r0,#$A3
	call vput
	mov r0,#mus
	inc @r0
	en i
	mov a,#P_TITLE
	call load
	call show
	mov r0,#clock
	mov a,@r0
	mov r0,#goal
	mov @r0,a
	mov a,#200
	call later
	mov r0,#clock		; 200 is too far for one wait
	mov a,@r0
	add a,#100
	mov r2,a
@2:	mov r0,#clock
	mov a,@r0
	xrl a,r2
	jnz @2
	call wait
	jmp scenes
	org $C00
scenes:	call scene
	mov r0,#scn
	inc @r0
	mov a,@r0
	xrl a,#4
	jnz scenes
	mov r0,#mus
	mov @r0,#0
	call hide
	mov a,#P_RESULT
	call load
	call result
	call show
@1:	jmp @1
; ---- one scene: half a second dark, then 125 pictures, one every four 50ths
; ---- the figures go: some emulators show them even while the chip is off, so they also leave the picture
hide:	mov r0,#sfl
	mov @r0,#0
	clr a
	mov r0,#$A0
	call vput
	mov r0,#0
@1:	clr a
	call vput
	mov a,r0
	add a,#4
	mov r0,a
	xrl a,#16
	jnz @1
	ret
scene:	call hide
	mov a,#25
	call later
	mov r0,#tick
	mov @r0,#0
	mov r0,#scn
	mov a,@r0
	mov r2,a
	rl a
	add a,r2
	add a,#P_SCENE
	call load
	call figures
	mov r0,#scn		; the lists of the moving parts
	mov a,@r0
	mov r2,a
	rl a
	add a,r2
	add a,#P_PARTS
	mov r3,a
	mov r4,#xtr
@1:	mov a,r3
	call lget
	mov r2,a
	mov a,r4
	mov r0,a
	mov a,r2
	call xput
	inc r0
	clr a			; the first wait is read in the first picture
	call xput
	inc r3
	inc r4
	inc r4
	mov a,r4
	xrl a,#xtr+6
	jnz @1
	call wait
	call show
	mov r0,#sfl
	inc @r0
	mov r0,#goal
	mov a,@r0
	mov r0,#from1
	call xput
	mov a,#25
	mov r0,#cnt
	call xput
pics:	call parts
	call bar
	mov a,r5
	call sum
	mov a,#4
	call later
	call wait
	mov r0,#cnt
	call xget
	dec a
	call xput
	jnz @3
	mov a,#25
	call xput
	mov r0,#clock		; how long did these 25 take?
	mov a,@r0
	mov r2,a
	mov r0,#from1
	call xget
	cpl a
	inc a
	add a,r2
	mov r3,a
	mov a,r2
	call xput
	mov r0,#scn
	mov a,@r0
	add a,#worst
	mov r0,a
	call xget
	mov r2,a
	cpl a
	add a,r3		; a carry: longer than the longest
	jnc @3
	mov a,r3
	call xput
@3:	mov r0,#tick
	inc @r0
	mov a,@r0
	xrl a,#125
	jnz pics
	ret
	org $E00
; ---- the moving parts: every one has a list of waits and moves
parts:	mov r4,#xtr
@1:	mov a,r4
	mov r0,a
	inc r0
	call xget
	jz @2
	dec a
	call xput
	jmp @5
@2:	mov a,r4		; the next line of its list
	mov r0,a
	call xget
	mov r3,a
	call lget
	jnz @3
	inc r3			; 0: go on at another place
	mov a,r3
	call lget
	mov r2,a
	mov a,r4
	mov r0,a
	mov a,r2
	call xput
	jmp @2
@3:	mov r2,a
	mov a,r4
	mov r0,a
	inc r0
	mov a,r2
	dec a
	call xput
	dec r0
	mov a,r3
	add a,#2
	call xput
	inc r3
	mov a,r3
	call lget
	jz @5			; only wait
	mov r3,a
	xrl a,#1
	jz @4
	mov a,r4
	mov r0,#nshape
	mov @r0,a
	mov a,r3
	call seek
	call block
	mov r0,#nshape
	mov a,@r0
	mov r4,a
	jmp @5
@4:	mov r0,#mus		; 1: the voice on or off
	mov a,@r0
	xrl a,#2
	mov @r0,a
@5:	inc r4
	inc r4
	mov a,r4
	xrl a,#xtr+6
	jnz @1
	ret
	org $800
; ---- the tables: places of the data, lists of moves
tget:	movp a,@a
	ret
;TABLES
	org $900
; ---- the same copier for every page of the parts
copy:	anl a,#15
	add a,#lo(jtab)
	jmpp @a
jtab:	db lo(j4),lo(j5),lo(j6),lo(j7),lo(j8),lo(j9),lo(j10),lo(j11),lo(j12),lo(j13),lo(j14),lo(j15)
j4:	sel mb0
	jmp $4F4
j5:	sel mb0
	jmp $5F4
j6:	sel mb0
	jmp $6F4
j7:	sel mb0
	jmp $7F4
j8:	jmp $8F4
j9:	jmp $9F4
j10:	jmp $AF4
j11:	jmp $BF4
j12:	jmp $CF4
j13:	jmp $DF4
j14:	jmp $EF4
j15:	jmp $FF4
; ---- the line at the top: every eighth picture half a cell
bar:	mov r0,#tick
	mov a,@r0
	anl a,#7
	xrl a,#4
	jnz @9
	mov a,@r0
	rr a
	rr a
	rr a
	anl a,#15
	mov r4,a
	rr a
	anl a,#7
	add a,#31
	mov r7,#$40
	call vp
	clr a
	mov r7,#$20
	call vp
	mov r2,#BARCOL
	mov r3,#$44
	mov a,r4
	jb0 @1
	jmp @2
@1:	mov r3,#$4C
@2:	call out
@9:	ret
; ---- the four figures of the first picture chip: two pictures of 8 bytes, four colours, four ways
figures: mov r4,#$80
@1:	call get
	mov r2,a
	mov a,r4
	mov r0,a
	mov a,r2
	call vput
	mov a,r4		; the third and fourth look like the first and second
	add a,#16
	mov r0,a
	mov a,r2
	call vput
	inc r4
	mov a,r4
	xrl a,#$90
	jnz @1
	mov r4,#2
@2:	call get
	mov r2,a
	mov a,r4
	mov r0,a
	mov a,r2
	call vput
	mov a,r4
	add a,#4
	mov r4,a
	xrl a,#18
	jnz @2
	mov r4,#xspr
@3:	call get
	mov r2,a
	mov a,r4
	mov r0,a
	mov a,r2
	call xput
	inc r4
	mov a,r4
	xrl a,#xspr+8
	jnz @3
	ret
	org $A00
; ---- the numbers of the result page
result:	mov r4,#0
@1:	mov a,r4		; pictures a second, the fewest: 1250 / the longest 25
	add a,#worst
	mov r0,a
	call xget
	mov r2,a
	mov r3,#0
	mov r6,#lo(1250)
	mov r7,#hi(1250)
@2:	mov a,r2
	cpl a
	inc a
	add a,r6
	mov r6,a
	mov a,r7
	addc a,#255
	mov r7,a
	jnc @3
	inc r3
	jmp @2
@3:	mov a,r4
	rl a
	add a,#ROW1
	mov r7,a
	mov r0,#px
	mov @r0,#COL1
	inc r0
	mov @r0,a
	call setpos
	mov a,r3
	mov r6,#$30
@4:	add a,#246
	jnc @5
	inc r6
	jmp @4
@5:	add a,#$3A
	mov r7,a
	mov r2,#NUMCOL
	mov a,r6
	mov r3,a
	mov a,r7
	mov r6,a
	call out
	mov a,r6
	mov r3,a
	call out
	inc r4
	mov a,r4
	xrl a,#4
	jnz @1
	mov r0,#px
	mov @r0,#COL2
	inc r0
	mov @r0,#ROW2
	call setpos
	mov r4,#h0
	mov r6,#0
@6:	mov a,r4
	mov r0,a
	mov a,@r0
	mov r7,a
	swap a
	call hex
	mov a,r7
	call hex
	mov a,r4		; is it the right one?
	mov r0,a
	add a,#lo(EXPECT)-h0
	movp a,@a
	xrl a,@r0
	orl a,r6
	mov r6,a
	inc r4
	mov a,r4
	xrl a,#h0+4
	jnz @6
	mov a,r6
	jz @8
	mov r0,#px		; no: NOT in front of the words
	mov @r0,#COL3
	inc r0
	mov @r0,#ROW3
	call setpos
	mov r3,#$4E
	call out
	mov r3,#$4F
	call out
	mov r3,#$54
	call out
@8:	ret
hex:	anl a,#15
	add a,#246
	jc @1
	add a,#$3A
	jmp @2
@1:	add a,#$41
@2:	mov r3,a
	call out
	ret
EXPECT:	db EXP0,EXP1,EXP2,EXP3
; ---- the rest of the interrupt lies here: the picture chip four figures, then the sound
	org $600
irq2x:	mov r0,#$A1
	movx a,@r0
	inc r7
	mov r0,#sfl
	mov a,@r0
	jz sound
	mov r0,#$A0		; the chip takes new places only while it is off
	clr a
	movx @r0,a
	mov r1,#0
if1:	orl p1,#8		; the middle of the way
	anl p1,#$EF
	mov a,r1
	add a,#xspr
	mov r0,a
	movx a,@r0
	mov r4,a
	orl p1,#$10
	anl p1,#$F7
	mov a,r1
	jb0 @1
	mov a,r7
	jmp @2
@1:	mov a,r7
	rr a
@2:	mov r0,a
	mov a,r1
	swap a
	add a,r0
	anl a,#63
	add a,#lo(SINE)
	movp a,@a
	add a,r4
	mov r4,a
	mov a,r1		; place 0 1, 4 5, 8 9, 12 13
	anl a,#6
	rl a
	mov r0,a
	mov a,r1
	anl a,#1
	add a,r0
	mov r0,a
	mov a,r4
	movx @r0,a
	inc r1
	mov a,r1
	xrl a,#8
	jnz if1
	mov r0,#$A0
	mov a,#$20
	movx @r0,a
sound:	jmp snd
SINE:	db SINES
	org $700
snd:	mov r0,#mus
	mov a,@r0
	jz snd8
	mov r0,#acc
	mov a,@r0
	add a,#3
	mov @r0,a
	add a,#206
	jnc snd2
	mov @r0,a		; the next note
	inc r6
	mov r5,#0
	mov a,r6
	anl a,#31
	add a,#lo(NOTES)
	movp a,@a
	add a,#lo(TONES)
	mov r4,a
	mov r0,#$A7
snd1:	mov a,r4
	movp a,@a
	movx @r0,a
	inc r4
	inc r0
	mov a,r0
	xrl a,#$AA
	jnz snd1
snd2:	mov r0,#mus
	mov a,@r0
	jb1 snd3
snd4:	mov a,r5
	add a,#lo(LOUD)
	jmp snd5
snd3:	mov a,r5		; the microphone: a low buzz in the tail of a note
	add a,#247
	jnc snd6
	mov r0,#$A7
	mov a,#$F8
	movx @r0,a
	inc r0
	clr a
	movx @r0,a
	inc r0
	mov a,r5
	anl a,#1
	swap a
	movx @r0,a
snd6:	mov a,r5
	add a,#lo(LOUDV)
snd5:	movp a,@a
	inc r5
snd8:	mov r0,#$AA
	movx @r0,a
	mov a,r2
	jmp irqend
NOTES:	db NOTELIST
TONES:	db TONELIST
LOUD:	db LOUDLIST
LOUDV:	db LOUDVLIST
	org $D00
lget:	movp a,@a
	ret
;LISTS
