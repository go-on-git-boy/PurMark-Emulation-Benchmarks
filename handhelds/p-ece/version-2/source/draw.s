; draw.s: the drawing, the sound and the start of the P/ECE. The first part lies in the fast memory inside the processor, the second stays in the cartridge
; r14: the tables, r15: always 0. The logic uses r0 and r1 only, so the rest is free here
; ---- START
; one line of a picture that lies flat or comes nearer: r2 where to, r1 place in the picture times 256, r6 step, r4 the line of the picture, r7 points
SPAN:
	ld.w r3,r1
	srl r3,#8
	ld.ub r3,r3
	add r3,r4
	ld.ub r5,[r3]
	ld.b [r2]+,r5
	sub r7,#1
	jrne.d SPAN
	add r1,r6
	ret
; hills: r4 the picture
SKY:
	ld.ub r8,[r15+hx_]
	sll r8,#8
	ld.w r6,#256
	ld.w r2,#FB
	ld.w r9,#HZ
@l:	ld.w r1,r8
	ld.w r7,#W
	call SPAN
	add r4,#256
	sub r9,#1
	jrne @l
	ret
LANDS:
	ld.w r4,#SKYT
	call SKY
	ld.w r9,#0
@l:	call DEPTH
	ld.ub r0,[r15+cam_]
	sll r0,#8
	ld.w r1,r6
	sll r1,#6
	sub r0,r1
	ld.w r1,r0
	ld.ub r3,[r3+LV-TABS]
	call LEVEL
	ld.w r7,#W
	call SPAN
	add r9,#1
	cmp r9,#GROUND
	jrne @l
	ret
; line r9 of the land: r6 step, r8 line of the picture times 256, r3 r9 behind the tables
DEPTH:
	ld.w r3,r14
	add r3,r9
	ld.w r6,r3
	add r6,r9
	ld.uh r6,[r6+DUT-TABS]
	ld.ub r8,[r3+VFAR-TABS]
	ld.ub r0,[r15+pos_]
	sll r0,#2
	add r8,r0
	and r8,#63
	sll r8,#8
	ret
; r4: line r8 in the picture for distance r3
LEVEL:
	sll r3,#14
	ld.w r4,#LANDT
	add r4,r3
	add r4,r8
	ret
ROADS:
	ld.w r4,#SKYT+HZ*256
	call SKY
	ld.w r9,#0
@l:	call DEPTH
	ld.ub r10,[r3+LV3-TABS]
	ld.ub r11,[r3+ROADW-TABS]
	ld.ub r12,[r9+mid_]
	ld.ub r0,[r9+mil_]
	ld.w r1,r12
	sll r1,#8
	or r1,r0
	sub r1,#8192
	mlt.w r1,r6
	ld.w r1,alr
	sra r1,#8
	ld.w r13,#32768
	sub r13,r1
	ld.w r1,r13
	ld.w r3,r10
	add r3,#5
	call LEVEL
	ld.w r7,#W
	call SPAN
	sub r12,#32
	ld.w r7,r12
	add r7,r11
	add r7,#1
	sub r12,r11
	cmp r12,#0
	jrge @a
	ld.w r12,#0
@a:	cmp r7,#W
	jrle @b
	ld.w r7,#W
@b:	sub r7,r12
	jrle @c
	sub r2,#W
	add r2,r12
	ld.w r1,r12
	mlt.w r1,r6
	ld.w r1,alr
	add r1,r13
	ld.w r3,r10
	add r3,#9
	call LEVEL
	ld.w r12,#W
	sub r12,r7
	call SPAN
	ld.w r2,r9
	add r2,#HZ+1
	sll r2,#7
	ld.w r0,#FB
	add r2,r0
@c:	add r9,#1
	cmp r9,#GROUND
	jrne @l
	ret
FLOORS:
	ld.w r2,#FB
	ld.w r6,#256
	ld.w r9,#0
	ld.ub r8,[r15+pos_]
	sll r8,#8
@l:	ld.w r4,r9
	and r4,#63
	sll r4,#8
	ld.w r0,#FLOORT
	add r4,r0
	ld.w r1,r8
	ld.w r7,#W
	call SPAN
	add r9,#1
	cmp r9,#SEE
	jrne @l
	ret
; a thing with its middle at x-32 and its lowest line above y-32
SPRITE:
	ld.ub r0,[r15+spr__p_]
	sll r0,#3
	add r0,r14
	ld.ub r3,[r0+SPTAB-TABS]
	ld.ub r5,[r0+SPTAB-TABS+2]
	ld.w r1,[r0+SPTAB-TABS+4]
	ld.w r0,#SPRT
	add r1,r0
	ld.ub r2,[r15+spr__x_]
	sub r2,#32
	ld.w r0,r3
	srl r0,#1
	sub r2,r0
	ld.ub r6,[r15+spr__y_]
	sub r6,#32
	ld.w r7,r6
	sub r6,r5
	cmp r7,#SEE
	jrle @a
	ld.w r7,#SEE
@a:	cmp r6,#0
	jrge @b
	mlt.w r6,r3
	ld.w r0,alr
	sub r1,r0
	ld.w r6,#0
@b:	sub r7,r6
	jrle @z
	ld.w r8,r2
	add r8,r3
	cmp r8,#W
	jrle @c
	ld.w r8,#W
@c:	cmp r2,#0
	jrge @d
	sub r1,r2
	ld.w r2,#0
@d:	sub r8,r2
	jrle @z
	sub r3,r8
	sll r6,#7
	add r2,r6
	ld.w r0,#FB
	add r2,r0
	ld.w r9,#W
	sub r9,r8
@l:	ld.w r10,r8
@i:	ld.b r4,[r1]+
	cmp r4,#0
	jrlt @s
	ld.b [r2],r4
@s:	sub r10,#1
	jrne.d @i
	add r2,#1
	add r1,r3
	sub r7,#1
	jrne.d @l
	add r2,r9
@z:	ret
; the way of one look through the maze: n_ the distance in 32nds of a cell, o_ the side, m_ the column of the stones
RAYS:
	ld.ub r3,[r15+dh_]
	sll r3,#8
	ld.ub r0,[r15+dl_]
	or r3,r0
	ld.h r3,r3
	ld.ub r4,[r15+eh_]
	sll r4,#8
	ld.ub r0,[r15+el_]
	or r4,r0
	ld.h r4,r4
	ld.ub r5,[r15+c_]
	add r5,r5
	sub r5,#63
	ld.w r0,r4
	mlt.w r0,r5
	ld.w r0,alr
	sra r0,#6
	mlt.w r5,r3
	sub r3,r0
	ld.w r0,alr
	sra r0,#6
	add r4,r0
	ld.ub r1,[r15+px_]
	sll r1,#8
	ld.ub r0,[r15+pxl_]
	or r1,r0
	ld.ub r2,[r15+py_]
	sll r2,#8
	ld.ub r0,[r15+pyl_]
	or r2,r0
	ld.w r5,#0
	ld.w r6,r14
	ld.w r0,#MAZE-TABS
	add r6,r0
	ld.ub r7,[r15+rob_]
	ld.ub r8,[r15+rob_+1]
	ld.ub r9,[r15+rob_+2]
	ld.ub r0,[r15+rob_+3]
	ld.w r13,#240
@l:	add r1,r3
	add r2,r4
	ld.w r10,r2
	srl r10,#8
	and r10,r13
	ld.uh r11,r1
	srl r11,#12
	or r10,r11
	ld.w r11,r6
	add r11,r10
	ld.ub r12,[r11]
	cmp r12,#0
	jrne @h
	cmp r10,r7
	jreq @r
	cmp r10,r8
	jreq @s
	cmp r10,r9
	jreq @u
	cmp r10,r0
	jreq @v
@n:	add r5,#1
	cmp r5,#DEEP
	jrne @l
	ld.w r5,#DEEP-1
	jp @h
@r:	ld.w r12,#0
	jp @t
@s:	ld.w r12,#1
	jp @t
@u:	ld.w r12,#2
	jp @t
@v:	ld.w r12,#3
@t:	ld.ub r11,[r15+c_]
	ld.b [r12+at_c_],r11
	ld.ub r10,[r12+seen_]
	cmp r10,#255
	jrne @n
	ld.b [r12+seen_],r5
	ld.b [r12+fst_],r11
	jp @n
@h:	sub r1,r3
	sub r2,r4
	sll r5,#2
	sra r3,#2
	sra r4,#2
	ld.w r9,#4
@q:	ld.uh r8,r1
	srl r8,#12
	add r1,r3
	add r2,r4
	add r5,#1
	ld.w r10,r2
	srl r10,#8
	and r10,r13
	ld.uh r11,r1
	srl r11,#12
	or r10,r11
	add r10,r6
	ld.ub r12,[r10]
	cmp r12,#0
	jrne @e
	sub r9,#1
	jrne @q
@e:	ld.b [r15+n_],r5
	ld.w r0,#0
	cmp r8,r11
	jreq @f
	ld.w r0,#1
	ld.w r1,r2
@f:	ld.b [r15+o_],r0
	srl r1,#7
	and r1,#31
	ld.b [r15+m_],r1
	ret
; the hall and the walls: 64 strips, two points wide
WALLS:
	ld.w r1,#HALLT
	ld.w r2,#FB
	ld.w r7,#SEE*32
@c:	ld.w r3,[r1]+
	ld.w [r2]+,r3
	sub r7,#1
	jrne @c
	ld.w r9,#0
	ld.w r10,#W
	ld.w r11,#FB
@l:	ld.ub r0,[r9+hh_]
	ld.w r3,r14
	add r3,r0
	ld.ub r5,[r3+WL-TABS]
	add r3,r0
	ld.uh r6,[r3+WSTEP-TABS]
	add r5,r5
	ld.ub r3,[r9+how_]
	add r5,r3
	sll r5,#5
	ld.ub r3,[r9+txu_]
	add r5,r3
	sll r5,#6
	ld.w r4,#WALLT
	add r4,r5
	ld.w r2,#MID
	sub r2,r0
	ld.w r7,#MID
	add r7,r0
	cmp r7,#SEE
	jrle @a
	ld.w r7,#SEE
@a:	ld.w r1,#0
	cmp r2,#0
	jrge @b
	mlt.w r2,r6
	ld.w r0,alr
	sub r1,r0
	ld.w r2,#0
@b:	sub r7,r2
	sll r2,#7
	add r2,r11
	ld.w r8,#8191
@i:	ld.w r3,r1
	and r3,r8
	srl r3,#7
	and r3,#-2
	add r3,r4
	ld.uh r5,[r3]
	ld.h [r2],r5
	add r2,r10
	sub r7,#1
	jrne.d @i
	add r1,r6
	add r11,#2
	add r9,#1
	cmp r9,#64
	jrne @l
	ret
; shades into patterns of four greys, in the order in which the display wants them
CONVERT:
	ld.w r2,#OUT
	ld.w r13,#120
	ld.w r8,#$03030303
	ld.w r7,r14
	ld.w r0,#PACK-TABS
	add r7,r0
@k:	ld.w r1,#FB
	add r1,r13
	ld.w r12,#22
@y:	ld.w r5,#BAY0
	call FOUR
	ld.w r5,#BAY1
	call FOUR
	ld.w r5,#BAY2
	call FOUR
	ld.w r5,#BAY3
	call FOUR
	sub r12,#1
	jrne @y
	sub r13,#8
	jrge @k
	ret
FOUR:
	ld.w r3,[r1]+
	add r3,r5
	srl r3,#4
	and r3,r8
	ld.w r4,r3
	srl r4,#6
	or r3,r4
	ld.w r4,r3
	srl r4,#12
	or r3,r4
	ld.ub r3,r3
	add r3,r3
	add r3,r7
	ld.uh r6,[r3]
	ld.w r3,[r1]
	add r1,#124
	add r3,r5
	srl r3,#4
	and r3,r8
	ld.w r4,r3
	srl r4,#6
	or r3,r4
	ld.w r4,r3
	srl r4,#12
	or r3,r4
	ld.ub r3,r3
	add r3,r3
	add r3,r7
	ld.uh r4,[r3]
	sll r4,#4
	or r4,r6
	ld.h [r2]+,r4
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
	pushn r12
	ld.w r1,#$40281
	ld.w r0,#2
	ld.b [r1],r0
	call PIECE
	popn r12
	reti
PIECE:
	ld.w r2,[r15+snext]
	ld.w r1,#$48230
	ld.w r0,#NSND
	ld.w [r1],r0
	ld.w [r1+4],r2
	ld.w r0,#1
	ld.h [r1+12],r0
	ld.w r0,#512
	xor r2,r0
	ld.w [r15+snext],r2
	ld.w r3,[r15+sph0]
	ld.w r4,[r15+sph1]
	ld.w r5,[r15+sinc0]
	ld.w r6,[r15+sinc1]
	ld.ub r7,[r15+vol0_]
	ld.ub r8,[r15+vol1_]
	ld.w r12,#NSND
	ld.ub r0,[r15+hiss_]
	cmp r0,#0
	jrne @h
@l:	ld.w r0,#750
	add r3,r5
	cmp r3,#0
	jrlt @l2
	add r0,r7
	jp @l3
@l2:	sub r0,r7
@l3:	add r4,r6
	cmp r4,#0
	jrlt @l5
	add r0,r8
	jp @l6
@l5:	sub r0,r8
@l6:	ld.h [r2]+,r0
	sub r12,#1
	jrne @l
	ld.w [r15+sph0],r3
	ld.w [r15+sph1],r4
	ret
@h:	ld.w r3,[r15+slfsr]
@m:	ld.w r0,#750
	add r0,r7
	ld.w r4,r3
	and r4,#1
	jreq @n
	sub r0,r7
	sub r0,r7
@n:	ld.w r4,r3
	srl r4,#3
	xor r4,r3
	and r4,#1
	srl r3,#1
	sll r4,#14
	or r3,r4
	ld.h [r2]+,r0
	ld.h [r2]+,r0
	sub r12,#2
	jrne @m
	ld.w [r15+slfsr],r3
	ret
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
	ld.w r14,#TABS
	ld.w r1,#0
	ld.w r2,#FASTCOPY
	ld.w r3,#IRAM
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
	ld.w r0,#1
	ld.w [r15+slfsr],r0
	ld.w r0,#SND
	ld.w [r15+snext],r0
	call PIECE
	call PIECE
	ld.w r0,#16
	ld.w psr,r0
	jp main_
; a whole picture: r0 0 the title, 1 the result
COPYPAGE:
	ld.w r1,#PAGET
	cmp r0,#0
	jreq @a
	ld.w r1,#ENDT
@a:	ld.w r2,#FB
	ld.w r7,#W*H/4
@c:	ld.w r3,[r1]+
	ld.w [r2]+,r3
	sub r7,#1
	jrne @c
	ret
; the strip below: name, and how far the scene is
STRIP:
	ld.ub r0,[r15+part_]
	ld.w r1,#STRIPT
	cmp r0,#0
	jreq @b
@a:	add r1,#W*9
	sub r0,#1
	jrne @a
@b:	ld.w r2,#FB+SEE*W
	ld.w r7,#W*9/4
@c:	ld.w r3,[r1]+
	ld.w [r2]+,r3
	sub r7,#1
	jrne @c
	ld.ub r5,[r15+gone_]
	ld.w r0,r5
	sll r0,#2
	add r5,r0
	jreq @z
	ld.w r2,#FB+82*W+72
	ld.w r6,#3
	ld.w r0,#0
@l:	ld.w r1,r2
	ld.w r7,r5
@i:	ld.b [r1]+,r0
	sub r7,#1
	jrne @i
	add r2,#W
	sub r6,#1
	jrne @l
@z:	ret
; letter ch_ at lx_, ly_
LETTER:
	ld.ub r2,[r15+ly_]
	sll r2,#7
	ld.ub r0,[r15+lx_]
	add r2,r0
	ld.w r0,#FB
	add r2,r0
	ld.ub r1,[r15+ch_]
	sll r1,#3
	ld.w r0,#FONT
	add r1,r0
	ld.w r6,#7
	ld.w r5,#48
@l:	ld.ub r3,[r1]+
	ld.w r7,#5
@i:	ld.w r4,r3
	and r4,#1
	jreq @s
	ld.b [r2],r5
@s:	srl r3,#1
	add r2,#1
	sub r7,#1
	jrne @i
	add r2,#W-5
	sub r6,#1
	jrne @l
	ret
; the two voices for note tone__tv_
PITCH:
	ld.ub r2,[r15+tone__tv_]
	sll r2,#2
	add r2,r14
	ld.w r0,[r2+INCS-TABS]
	ld.w [r15+sinc0],r0
	srl r0,#1
	ld.w [r15+sinc1],r0
	ret
; to the display: 16 columns of 8 points, each with its place first
SHOW:
	ld.w r9,#0
	ld.w r10,#OUT
	ld.w r5,#$402D9
	ld.w r6,#$401F5
	ld.w r7,#$48220
@l:	ld.w r0,#0
	ld.b [r5],r0
	ld.b [r6],r0
	ld.w r0,#8
	ld.b [r6],r0
	ld.w r0,r14
	add r0,r9
	ld.ub r0,[r0+PAGES-TABS]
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
	add r10,#175
	add r9,#1
	cmp r9,#16
	jrne @l
	ret
