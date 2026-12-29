; game.s: the program of the P/ECE. The start and the interrupts, a painter for figures and lines in the own order of the display,
; the unpacker of the lists of figures, the sound, the check number and the result page.
; r15 is always 0: variables lie below 8192. The first part of the program lies in the fast memory inside the processor.
ticks = $100
last = $101
count = $102
low = $103
sc = $104
scene = $105
odd = $106
check = $108
lowest = $10c
frames = $110
strm = $114
dst = $118
apos = $11c
asamp = $120
aprev = $124
aindex = $128
abuf = $12c
nops = $130
turn = $138
ri = $13c
unit = $13d
FB = $103000 ; the picture, in the order in which it goes to the display: 16 columns of 8 points, 176 bytes each
SCRATCH = $103c00 ; what falls beside the display goes here
SND = $104000
LIST = $110000
NSND = 240
; ---- START
	org $400
; a figure: r1 which, r2 x, r3 y
SPRITE:
	ld.w r0,#SPRTAB
	sll r1,#3
	add r0,r1
	ld.w r4,[r0]+
	ld.ub r6,[r0]+
	ld.ub r7,[r0]+
	ld.w r5,r7
	add r5,r7
	add r5,r7
	cmp r3,#0
	jrge @top
	add r7,r3
	ld.w r0,r3
	add r0,r0
	add r0,r3
	sub r4,r0
	ld.w r3,#0
@top:
	ld.w r0,#88
	sub r0,r3
	cmp r7,r0
	jrle @low
	ld.w r7,r0
@low:
	cmp r7,#0
	jrle @done
	ld.w r8,r2
	sra r8,#3
	ld.w r9,r2
	and r9,#7
	add r3,r3
	ld.w r0,#FB
	add r3,r0
	ld.w r0,#15
	sub r0,r8
	ld.w r1,#176
	mlt.w r0,r1
	ld.w r0,alr
	add r3,r0
; r3 the place of the column, r4 the figure, r5 bytes of one column, r6 columns left, r7 lines, r8 column of the display, r9 shift
@column:
	cmp r9,#0
	jreq @straight
	ld.w r10,r3
	cmp r8,#16
	jrult @ain
	ld.w r10,#SCRATCH
@ain:
	ld.w r11,r3
	sub r11,#63
	sub r11,#63
	sub r11,#50
	ld.w r0,r8
	add r0,#1
	cmp r0,#16
	jrult @bin
	cmp r8,#16
	jruge @next
	ld.w r11,#SCRATCH+512
@bin:
	ld.w r12,r4
	ld.w r2,r7
@l:	ld.ub r0,[r12]+
	cmp r0,#0
	jreq @skip
	sll r0,r9
	ld.ub r1,[r12]+
	sll r1,r9
	not r0,r0
	ld.ub r13,[r10]
	and r13,r0
	or r13,r1
	ld.b [r10]+,r13
	ld.ub r1,[r12]+
	sll r1,r9
	ld.ub r13,[r10]
	and r13,r0
	or r13,r1
	ld.b [r10]+,r13
	sub r12,#2
	srl r0,#8
	ld.ub r1,[r12]+
	sll r1,r9
	srl r1,#8
	ld.ub r13,[r11]
	and r13,r0
	or r13,r1
	ld.b [r11]+,r13
	ld.ub r1,[r12]+
	sll r1,r9
	srl r1,#8
	ld.ub r13,[r11]
	and r13,r0
	or r13,r1
	ld.b [r11]+,r13
	sub r2,#1
	jrne @l
	jp @next
@skip:
	add r12,#2
	add r10,#2
	add r11,#2
	sub r2,#1
	jrne @l
	jp @next
@straight:
	cmp r8,#16
	jruge @next
	ld.w r10,r3
	ld.w r12,r4
	ld.w r2,r7
@s:	ld.ub r0,[r12]+
	cmp r0,#0
	jreq @t
	not r0,r0
	ld.ub r1,[r12]+
	ld.ub r13,[r10]
	and r13,r0
	or r13,r1
	ld.b [r10]+,r13
	ld.ub r1,[r12]+
	ld.ub r13,[r10]
	and r13,r0
	or r13,r1
	ld.b [r10]+,r13
	sub r2,#1
	jrne @s
	jp @next
@t:	add r12,#2
	add r10,#2
	sub r2,#1
	jrne @s
@next:
	add r4,r5
	add r8,#1
	sub r3,#63
	sub r3,#63
	sub r3,#50
	sub r6,#1
	jrne @column
@done:
	ret
; a line of shade r1 from r2,r3 to r4,r5, as art.py draws it: one step along the longer side for every point
LINE:
	ld.w r6,r4
	ld.w r8,#1
	sub r6,r2
	jrge @a
	not r6,r6
	add r6,#1
	ld.w r8,#-1
@a:	ld.w r7,r5
	ld.w r9,#1
	sub r7,r3
	jrge @b
	not r7,r7
	add r7,#1
	ld.w r9,#-1
@b:	ld.w r10,r6 ; r10 the longer side, r11 the shorter one, r12 1 when the longer one lies flat
	ld.w r11,r7
	ld.w r12,#1
	cmp r6,r7
	jrge @c
	ld.w r10,r7
	ld.w r11,r6
	ld.w r12,#0
@c:	ld.w r4,r10
	srl r4,#1
	ld.w r5,r10
	add r5,#1
@l:	ld.w r0,r2
	sra r0,#3
	ld.w r6,#15
	sub r6,r0
	ld.w r7,#176
	mlt.w r6,r7
	ld.w r6,alr
	add r6,r3
	add r6,r3
	ld.w r0,#FB
	add r6,r0
	ld.w r7,#1
	ld.w r0,r2
	and r0,#7
	sll r7,r0
	ld.ub r0,[r6]
	or r0,r7
	ld.w r13,r1
	and r13,#2
	jrne @d
	xor r0,r7
@d:	ld.b [r6]+,r0
	ld.ub r0,[r6]
	or r0,r7
	ld.w r13,r1
	and r13,#1
	jrne @e
	xor r0,r7
@e:	ld.b [r6],r0
	ld.w r0,#0
	sub r4,r11
	jrge @f
	add r4,r10
	ld.w r0,#1
@f:	cmp r12,#0
	jreq @tall
	add r2,r8
	cmp r0,#0
	jreq @m
	add r3,r9
	jp @m
@tall:
	add r3,r9
	cmp r0,#0
	jreq @m
	add r2,r8
@m:	sub r5,#1
	jrne @l
	ret
; one list of figures and lines, from r13 to its end mark
LISTRUN:
	ld.ub r1,[r13]+
	ld.ub r0,[r13]+
	cmp r1,#$80
	jruge @special
	sll r1,#8
	or r1,r0
	ld.ub r2,[r13]+
	sub r2,#32
	sub r2,#32
	ld.ub r3,[r13]+
	sub r3,#32
	sub r3,#32
	ld.w r0,#nops
	ld.w [r0],r13
	call SPRITE
	ld.w r0,#nops
	ld.w r13,[r0]
	jp LISTRUN
@special:
	jrne @notbg
	ld.w r1,#BGSIZE
	mlt.w r0,r1
	ld.w r1,alr
	ld.w r0,#BGS
	add r1,r0
	ld.w r2,#FB
	ld.w r3,#704
@bg:	ld.w r0,[r1]+
	ld.w [r2]+,r0
	sub r3,#1
	jrne @bg
	jp LISTRUN
@notbg:
	cmp r1,#$81
	jrne @notline
	ld.w r1,r0
	ld.ub r2,[r13]+
	ld.ub r3,[r13]+
	ld.ub r4,[r13]+
	ld.ub r5,[r13]+
	ld.w r0,#nops
	ld.w [r0],r13
	call LINE
	ld.w r0,#nops
	ld.w r13,[r0]
	jp LISTRUN
@notline:
	cmp r1,#$82
	jrne @end
	ld.ub r1,[r13]+ ; a group that many pictures share; it has no group inside
	sll r1,#8
	or r0,r1
	sll r0,#2
	ld.w r1,#GROUPS
	add r0,r1
	ld.w r0,[r0]
	ld.w r1,#nops+4
	ld.w [r1],r13
	ld.w r13,r0
	call LISTRUN
	ld.w r1,#nops+4
	ld.w r13,[r1]
	jp LISTRUN
@end:
	ret
; unpack r2 more bytes of the list: from r0 to r1
UNPACK:
	add r2,r1
@n:	cmp r1,r2
	jruge @z
	ld.ub r3,[r0]+
	cmp r3,#$80
	jruge @back
	add r3,#1
@a:	ld.ub r4,[r0]+
	ld.b [r1]+,r4
	sub r3,#1
	jrne @a
	jp @n
@back:
	and r3,#127
	add r3,#3
	ld.ub r5,[r0]+
	ld.ub r4,[r0]+
	sll r4,#8
	or r5,r4
	ld.w r6,r1
	sub r6,r5
@b:	ld.ub r4,[r6]+
	ld.b [r1]+,r4
	sub r3,#1
	jrne @b
	jp @n
@z:	ret
; the check number goes through every word of every picture
HASH:
	ld.w r1,#FB
	ld.w r2,#704
	ld.w r3,[r15+check]
@h:	rl r3,#5
	ld.w r0,[r1]+
	add r3,r0
	sub r2,#1
	jrne @h
	ld.w [r15+check],r3
	ret
; to the display: 16 columns of 8 points, each with its place first
SHOW:
	ld.w r9,#0
	ld.w r10,#FB
	ld.w r5,#$402D9
	ld.w r6,#$401F5
	ld.w r7,#$48220
@l:	ld.w r0,#0
	ld.b [r5],r0
	ld.b [r6],r0
	ld.w r0,#8
	ld.b [r6],r0
	ld.w r0,#PAGES
	add r0,r9
	ld.ub r0,[r0]
	ld.b [r6],r0
	ld.w r0,#2
	ld.b [r5],r0
	ld.w r0,#175
	ld.w [r7],r0
	ld.ub r1,[r10]
	add r10,#1
	ld.w [r7+4],r10
	ld.w r0,#1
	ld.h [r7+12],r0
	ld.b [r6],r1
	add r10,#63
	add r10,#63
	add r10,#49
	add r9,#1
	cmp r9,#16
	jrne @l
	ret
; 60 times a second
CLOCK:
	pushn r1
	ld.ub r0,[r15+ticks]
	add r0,#1
	ld.b [r15+ticks],r0
	ld.w r1,#$40282
	ld.w r0,#4
	ld.b [r1],r0
	popn r1
	reti
; the sound: one piece plays while the next one is made
SOUND:
	pushn r13
	ld.w r12,alr
	ld.w r13,ahr
	ld.w r1,#$40281
	ld.w r0,#2
	ld.b [r1],r0
	call PIECE
	ld.w alr,r12
	ld.w ahr,r13
	popn r13
	reti
; NSND values of 32000 a second: one value of the music for every RATEK of them, with a straight way between
PIECE:
	ld.w r2,[r15+abuf]
	ld.w r1,#$48230
	ld.w r0,#NSND
	ld.w [r1],r0
	ld.w [r1+4],r2
	ld.w r0,#1
	ld.h [r1+12],r0
	ld.w r0,#512
	xor r2,r0
	ld.w [r15+abuf],r2 ; r2 is now the piece that does not play
	ld.w r3,[r15+apos]
	ld.w r4,[r15+asamp]
	ld.w r5,[r15+aindex]
	ld.w r6,[r15+aprev]
	ld.w r7,#NSND/RATEK
	ld.w r0,#MUSICEND
	cmp r3,r0
	jrult @byte
	ld.w r0,#750
	ld.w r7,#NSND
@quiet:
	ld.h [r2]+,r0
	sub r7,#1
	jrne @quiet
	ret
@byte:
	ld.ub r10,[r3]+
@nibble:
	ld.w r0,r5
	add r0,r0
	ld.w r1,#STEPS
	add r0,r1
	ld.uh r8,[r0]
	ld.w r9,r8
	srl r9,#3
	ld.w r1,r10
	and r1,#4
	jreq @b2
	add r9,r8
@b2:	ld.w r1,r10
	and r1,#2
	jreq @b1
	ld.w r1,r8
	srl r1,#1
	add r9,r1
@b1:	ld.w r1,r10
	and r1,#1
	jreq @b0
	ld.w r1,r8
	srl r1,#2
	add r9,r1
@b0:	ld.w r1,r10
	and r1,#8
	jreq @plus
	sub r4,r9
	ld.w r0,#-32768
	cmp r4,r0
	jrge @idx
	ld.w r4,r0
	jp @idx
@plus:
	add r4,r9
	ld.w r0,#32767
	cmp r4,r0
	jrle @idx
	ld.w r4,r0
@idx:	ld.w r1,r10
	and r1,#7
	sub r1,#4
	jrge @up
	sub r5,#1
	jrge @out
	ld.w r5,#0
	jp @out
@up:	add r1,#1
	add r1,r1
	add r5,r1
	cmp r5,#63
	jrle @out
	ld.w r0,#88
	cmp r5,r0
	jrle @out
	ld.w r5,r0
@out:	ld.w r0,#GAIN
	mlt.w r0,r4
	ld.w r0,alr
	sra r0,#8
	sra r0,#8
	add r0,#750 ; the new place; r6 is the old one
	ld.w r1,r0
	sub r1,r6
	ld.w r8,#65536/RATEK
	mlt.w r1,r8
	ld.w r1,alr
	ld.w r8,r6
	sll r8,#8
	sll r8,#8
	ld.w r9,#RATEK
@way:	add r8,r1
	ld.w r11,r8
	sra r11,#8
	sra r11,#8
	ld.h [r2]+,r11
	sub r9,#1
	jrne @way
	ld.w r6,r0
	srl r10,#4
	sub r7,#1
	jreq @fin
	ld.w r0,r7
	and r0,#1
	jreq @byte
	jp @nibble
@fin:	ld.w [r15+apos],r3
	ld.w [r15+asamp],r4
	ld.w [r15+aindex],r5
	ld.w [r15+aprev],r6
	ret
FASTEND:
; ---- START
	org $C00000
	dw BEGIN&65535,BEGIN>>16
	org $C0005C
	dw SOUND&65535,SOUND>>16
	org $C00078
	dw CLOCK&65535,CLOCK>>16
	org $C00400
BEGIN:
	ld.w r0,#$2000
	ld.w sp,r0
	ld.w r15,#0
	ld.w r1,#$48120
	ld.w r0,#2
	ld.h [r1+6],r0
	ld.h [r1+10],r0
	ld.w r0,#$C00000
	ld.w [r1+20],r0
	ld.w r1,#0
	ld.w r2,#FASTCOPY
	ld.w r3,#$400
	ld.w r4,#FASTEND
	ld.w r0,#0
@a:	ld.b [r1]+,r0
	cmp r1,r3
	jrne @a
@b:	ld.ub r0,[r2]+
	ld.b [r1]+,r0
	cmp r1,r4
	jrult @b
	ld.w r1,#$40147
	ld.w r0,#12
	ld.b [r1],r0
; start the clock of the pictures half a picture late, so that a picture goes to the display in the middle of one of its screen refreshes
	ld.w r0,#PHASE
@ph:	sub r0,#1
	jrne @ph
	ld.w r1,#$48180
	ld.w r0,#6249
	ld.h [r1+2],r0
	ld.w r0,#3
	ld.h [r1+6],r0
	ld.w r1,#$40260
	ld.w r0,#7 ; writing 1 takes an interrupt back
	ld.b [r1+63],r0
	ld.w r0,#$30
	ld.b [r1+3],r0
	ld.w r0,#3
	ld.b [r1+6],r0
	ld.w r0,#2
	ld.b [r1+17],r0
	ld.w r0,#4
	ld.b [r1+18],r0
	ld.w r1,#SND
	ld.w r2,#512
	ld.w r0,#750
@q:	ld.h [r1]+,r0
	sub r2,#1
	jrne @q
	ld.w r0,#SND
	ld.w [r15+abuf],r0
	ld.w r0,#MUSIC
	ld.w [r15+apos],r0
	ld.w r0,#750
	ld.w [r15+aprev],r0
	call PIECE
	call PIECE
	ld.w r0,#16
	ld.w psr,r0
; the show: the title and the four scenes, each a packed list of its pictures
	ld.ub r0,[r15+ticks]
	ld.b [r15+last],r0
SCENE:
	ld.ub r0,[r15+scene]
	sll r0,#2
	ld.w r1,#STREAMS
	add r1,r0
	ld.w r2,[r1]
	ld.w [r15+strm],r2
	ld.w r1,#COUNTS
	add r1,r0
	ld.w r2,[r1]
	ld.w [r15+frames],r2
	ld.w r0,#LIST
	ld.w [r15+dst],r0
	ld.w r0,#0
	ld.b [r15+count],r0
	ld.b [r15+sc],r0
	ld.w r0,#60
	ld.b [r15+low],r0
FRAME:
	ld.w r0,[r15+strm]
	ld.ub r2,[r0]+
	ld.ub r3,[r0]+
	sll r3,#8
	or r2,r3
	ld.w r1,[r15+dst]
	ld.w r13,r1
	call UNPACK
	ld.w [r15+strm],r0
	ld.w [r15+dst],r1
	call LISTRUN
; wait for the 60th of a second of this picture
@w:	ld.ub r0,[r15+ticks]
	ld.ub r1,[r15+last]
	sub r0,r1
	ld.ub r0,r0
	cmp r0,#0
	jrne @go
	halt
	jp @w
@go:	ld.ub r1,[r15+last]
	add r1,r0
	ld.b [r15+last],r1
	call SHOW
	ld.ub r1,[r15+ticks]
	ld.ub r2,[r15+last]
	ld.ub r3,[r15+sc]
	ld.ub r4,[r15+count]
	add r4,#1
	add r3,r0
	ld.w r5,#60
	cmp r3,r5
	jrlt @k
	sub r3,r5
	ld.ub r6,[r15+low]
	cmp r4,r6
	jrge @j
	ld.b [r15+low],r4
@j:	ld.w r4,#0
@k:	ld.b [r15+sc],r3
	ld.b [r15+count],r4
	call HASH
	ld.w r0,[r15+frames]
	sub r0,#1
	ld.w [r15+frames],r0
	cmp r0,#0
	jrne FRAME
	ld.ub r0,[r15+scene]
	cmp r0,#0
	jreq @title
	ld.w r1,#lowest-1
	add r1,r0
	ld.ub r2,[r15+low]
	ld.b [r1],r2
@title:
	add r0,#1
	ld.b [r15+scene],r0
	cmp r0,#5
	jrne SCENE
; the result page
	ld.w r13,#RESULT
	call LISTRUN
	ld.w r0,#0
	ld.b [r15+ri],r0
@low:	ld.ub r11,[r15+ri]
	ld.w r0,#lowest
	add r0,r11
	ld.ub r10,[r0]
	ld.w r12,#0
@tens:	cmp r10,#10
	jrlt @units
	sub r10,#10
	add r12,#1
	jp @tens
@units:
	ld.b [r15+unit],r10
	ld.w r1,#CHAR0
	add r1,r12
	ld.w r2,#LOWX
	call ROWY
	call SPRITE
	ld.w r1,#CHAR0
	ld.ub r0,[r15+unit]
	add r1,r0
	ld.w r2,#LOWX+4
	call ROWY
	call SPRITE
	ld.ub r11,[r15+ri]
	add r11,#1
	ld.b [r15+ri],r11
	cmp r11,#4
	jrne @low
	ld.w r0,[r15+check]
	ld.w [r15+turn],r0
	ld.w r0,#0
	ld.b [r15+ri],r0
@hex:	ld.w r12,[r15+turn]
	rl r12,#4
	ld.w [r15+turn],r12
	and r12,#15
	ld.w r1,#CHAR0
	add r1,r12
	ld.ub r2,[r15+ri]
	sll r2,#2
	ld.w r0,#CHECKX
	add r2,r0
	ld.w r3,#CHECKY
	call SPRITE
	ld.ub r11,[r15+ri]
	add r11,#1
	ld.b [r15+ri],r11
	cmp r11,#8
	jrne @hex
	ld.w r1,#RIGHT
	ld.w r0,[r15+check]
	ld.w r2,#EXPECT
	cmp r0,r2
	jreq @r
	ld.w r1,#WRONG
@r:	ld.w r2,#SAYX
	ld.w r3,#CHECKY
	call SPRITE
@v:	ld.ub r0,[r15+ticks]
	ld.ub r1,[r15+last]
	cmp r0,r1
	jrne @y
	halt
	jp @v
@y:	call SHOW
END:	halt
	jp END
ROWY:
	ld.ub r11,[r15+ri]
	ld.w r3,r11
	sll r3,#3
	sub r3,r11
	ld.w r0,#LOWY
	add r3,r0
	ret
