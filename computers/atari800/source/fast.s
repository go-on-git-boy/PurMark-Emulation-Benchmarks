;  the chips, the interrupt for every picture and the fast drawing
	.include "machine.inc"
	.globl ticks,bx,by,bn,bw,beat,bp,dx,dy,rx,ry,base,rcx,rbend,rq,rdep,rside,ru,dl
	.globl stage,race,ev_t,ev_p,ev_x,ev_c,ev_s,st_x,st_c,st_s
	.globl pri,cols,rh,rc,rm,mid,row0,start_chips,wait,draw3,draw4,wipe3,wipe4,wipe,fillv,invert,ray,columns,landlist,roadmid,roadlist,show,quiet,start
	.section .zp.bss,"aw",@nobits
ticks:	.zero 2
bx:	.zero 1
by:	.zero 1
bn:	.zero 1
bw:	.zero 1
beat:	.zero 1
stage:	.zero 1
bp:	.zero 2
dx:	.zero 2
dy:	.zero 2
rx:	.zero 2
ry:	.zero 2
base:	.zero 2
rcx:	.zero 2
rbend:	.zero 2
rq:	.zero 1
rdep:	.zero 1
rside:	.zero 1
ru:	.zero 1
cell:	.zero 1
dl:	.zero 2
p:	.zero 2
q:	.zero 2
t0:	.zero 1
t1:	.zero 1
t2:	.zero 1
xd:	.zero 2
xx:	.zero 2
	.section .bss,"aw",@nobits
cols:	.zero 16
pri:	.zero 1
rh:	.zero 40
rc:	.zero 40
rm:	.zero 40
mid:	.zero 44
row0:	.zero 1
race:	.zero 1
evi:	.zero 1
	.section .more,"aw",@nobits
ev_t:	.zero 13
ev_p:	.zero 12
ev_x:	.zero 12
ev_c:	.zero 12
ev_s:	.zero 12
st_x:	.zero 4
st_c:	.zero 4
st_s:	.zero 4
	.section .text,"ax",@progbits
start:	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	sta IRQEN
	ldx #0xFF
	txs
	ldx #ZPFREE
.La53:	sta 0,x
	inx
	bne .La53
	ldx #0
.La57:	sta 0x0500,x
	sta 0x0600,x
	sta 0x0700,x
	inx
	bne .La57
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc0+1
	jmp main
start_chips:
	ldx #0
	txa
.La70:	sta GTIA,x
	inx
	cpx #0x1D
	bne .La70
	lda #0x0C
	sta CHBASE
	lda #2
	sta CHACTL
	lda #0
	sta HSCROL
	sta VSCROL
	lda #3
	sta POKEY+15		;  sound on
	lda #0
	sta POKEY+8
	lda #<vbi
	sta VBIV
	lda #>vbi
	sta VBIV+1
	lda #<dli
	sta DLIV
	lda #>dli
	sta DLIV+1
	lda #0x40
	sta NMIEN
	rts
show:	sta DLISTL
	stx DLISTL+1
	rts
wait:	lda ticks
.La100:	cmp ticks
	beq .La100
	rts
;  every picture: colours of the top line, the counter, the music. The 800's ROM has saved A, X, Y, the 5200's hasn't
vbi:
	.if SAVE
	pha
	txa
	pha
	tya
	pha
	.endif
	cld
	lda #0
	sta stage
	sta COLBK
	sta COLPF2
	sta COLPF0
	lda #1
	sta PRIOR
	lda #0x0E
	sta COLPF1
	lda race
	beq 2f
	ldx #3			; the first figure of each player
1:	lda st_x,x
	sta GTIA,x
	lda st_c,x
	sta GTIA+0x12,x
	lda st_s,x
	sta GTIA+8,x
	dex
	bpl 1b
	lda #0
	sta evi
2:	inc ticks
	bne .La125
	inc ticks+1
.La125:	lda beat
	beq .L37_2
	lda ticks
	and #7
	beq .L37_1
	lda ticks
	and #3
	bne .L37_2
	lda #0
	sta POKEY+5
	jmp .L37_2
.L37_1:	lda ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda tune,x
	sta POKEY+0
	lda #0xA5
	sta POKEY+1
	txa
	lsr
	lsr
	tay
	lda bass,y
	sta POKEY+2
	lda #0xA4
	sta POKEY+3
	lda #8
	sta POKEY+4
	txa
	and #3
	cmp #1
	lda #0x84
	bcs .La162
	lda #0x88
.La162:	sta POKEY+5
.L37_2:	pla
	tay
	pla
	tax
	pla
	rti
;  four new colours at a line
dli:	pha
	txa
	pha
	ldx stage
	cpx #8
	bcs change
	lda cols,x
	sta WSYNC
	sta COLBK
	lda cols+1,x
	sta COLPF0
	lda cols+2,x
	sta COLPF1
	lda cols+3,x
	sta COLPF2
	inx
	inx
	inx
	inx
	stx stage
	lda pri
	sta PRIOR
	pla
	tax
	pla
	rti
; race: a figure that was shown is over, the next one takes its place
change:	tya
	pha
	ldx evi
1:	ldy ev_p,x
	lda ev_x,x
	sta GTIA,y
	lda ev_c,x
	sta GTIA+0x12,y
	lda ev_s,x
	sta GTIA+8,y
	inx
	lda ev_t,x
	cmp ev_t-1,x
	beq 1b
	stx evi
	pla
	tay
	pla
	tax
	pla
	rti
quiet:	lda #0
	ldx #8
.La196:	sta POKEY,x
	dex
	bpl .La196
	rts
wipe:	lda #0
	ldy bn
.La202:	dey
	sta (base),y
	bne .La202
	rts
fillv:	lda bw
	ldy bn
.La208:	dey
	sta (base),y
	bne .La208
	rts
;  the land: 64 lines of 64 bytes, and once more with the colours changed over
invert:
	lda #<landp
	sta p
	lda #>landp
	sta p+1
	lda #0x10
	sta q
	sta q+1			; the picture at 1010, the one with changed colours at 1A10
	ldx #10
	ldy #0
1:	lda (p),y
	sta (q),y
	pha
	lda q+1
	clc
	adc #10
	sta q+1
	pla
	eor #0x55
	sta (q),y
	lda q+1
	sec
	sbc #10
	sta q+1
	iny
	bne 1b
	inc p+1
	inc q+1
	dex
	bne 1b
	rts
;  pictures of 3 bytes by 16 lines and 4 bytes by 9 lines at bx, by of a bitmap of 40 bytes a line. bp: the picture, whose lines are 40 bytes apart too
where:	ldy by
	lda ylo,y
	clc
	adc base
	sta p
	lda yhi,y
	adc base+1
	sta p+1
	lda bx
	lsr
	lsr
	clc
	adc p
	sta p
	bcc 1f
	inc p+1
1:	rts
downq:	clc
	lda bp
	adc #240
	sta bp
	bcc downp
	inc bp+1
downp:	clc
	lda p
	adc #240
	sta p
	bcc 1f
	inc p+1
1:	rts
draw3:	jsr where
	lda bx
	and #3
	bne 1f	; at a whole byte the figure is only 2 bytes wide
	jsr rd2_6
	jsr downq
	jsr rd2_6
	jsr downq
	jmp rd2_4
1:
	jsr rd3_6
	jsr downq
	jsr rd3_6
	jsr downq
	jmp rd3_4
draw4:	jsr where
	jsr rd4_6
	jsr downq
	jmp rd4_3
wipe3:	jsr where
	lda bx
	and #3
	bne 1f
	jsr re2_6
	jsr downp
	lda #0
	jsr re2_6
	jsr downp
	lda #0
	jmp re2_4
1:
	lda #0
	jsr re3_6
	jsr downp
	lda #0
	jsr re3_6
	jsr downp
	lda #0
	jmp re3_4
wipe4:	jsr where
	lda #0
	jsr re4_6
	jsr downp
	lda #0
	jmp re4_3
rd2_6:
	ldy #201
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #200
	lda (bp),y
	ora (p),y
	sta (p),y
rd2_5:
	ldy #161
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #160
	lda (bp),y
	ora (p),y
	sta (p),y
rd2_4:
	ldy #121
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #120
	lda (bp),y
	ora (p),y
	sta (p),y
rd2_3:
	ldy #81
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #80
	lda (bp),y
	ora (p),y
	sta (p),y
rd2_2:
	ldy #41
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #40
	lda (bp),y
	ora (p),y
	sta (p),y
rd2_1:
	ldy #1
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #0
	lda (bp),y
	ora (p),y
	sta (p),y
	rts
re2_6:
	ldy #201
	sta (p),y
	ldy #200
	sta (p),y
re2_5:
	ldy #161
	sta (p),y
	ldy #160
	sta (p),y
re2_4:
	ldy #121
	sta (p),y
	ldy #120
	sta (p),y
re2_3:
	ldy #81
	sta (p),y
	ldy #80
	sta (p),y
re2_2:
	ldy #41
	sta (p),y
	ldy #40
	sta (p),y
re2_1:
	ldy #1
	sta (p),y
	ldy #0
	sta (p),y
	rts
rd3_6:
	ldy #202
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #201
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #200
	lda (bp),y
	ora (p),y
	sta (p),y
rd3_5:
	ldy #162
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #161
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #160
	lda (bp),y
	ora (p),y
	sta (p),y
rd3_4:
	ldy #122
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #121
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #120
	lda (bp),y
	ora (p),y
	sta (p),y
rd3_3:
	ldy #82
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #81
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #80
	lda (bp),y
	ora (p),y
	sta (p),y
rd3_2:
	ldy #42
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #41
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #40
	lda (bp),y
	ora (p),y
	sta (p),y
rd3_1:
	ldy #2
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #1
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #0
	lda (bp),y
	ora (p),y
	sta (p),y
	rts
rd4_6:
	ldy #203
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #202
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #201
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #200
	lda (bp),y
	ora (p),y
	sta (p),y
rd4_5:
	ldy #163
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #162
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #161
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #160
	lda (bp),y
	ora (p),y
	sta (p),y
rd4_4:
	ldy #123
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #122
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #121
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #120
	lda (bp),y
	ora (p),y
	sta (p),y
rd4_3:
	ldy #83
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #82
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #81
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #80
	lda (bp),y
	ora (p),y
	sta (p),y
rd4_2:
	ldy #43
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #42
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #41
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #40
	lda (bp),y
	ora (p),y
	sta (p),y
rd4_1:
	ldy #3
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #2
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #1
	lda (bp),y
	ora (p),y
	sta (p),y
	ldy #0
	lda (bp),y
	ora (p),y
	sta (p),y
	rts
re3_6:
	ldy #202
	sta (p),y
	ldy #201
	sta (p),y
	ldy #200
	sta (p),y
re3_5:
	ldy #162
	sta (p),y
	ldy #161
	sta (p),y
	ldy #160
	sta (p),y
re3_4:
	ldy #122
	sta (p),y
	ldy #121
	sta (p),y
	ldy #120
	sta (p),y
re3_3:
	ldy #82
	sta (p),y
	ldy #81
	sta (p),y
	ldy #80
	sta (p),y
re3_2:
	ldy #42
	sta (p),y
	ldy #41
	sta (p),y
	ldy #40
	sta (p),y
re3_1:
	ldy #2
	sta (p),y
	ldy #1
	sta (p),y
	ldy #0
	sta (p),y
	rts
re4_6:
	ldy #203
	sta (p),y
	ldy #202
	sta (p),y
	ldy #201
	sta (p),y
	ldy #200
	sta (p),y
re4_5:
	ldy #163
	sta (p),y
	ldy #162
	sta (p),y
	ldy #161
	sta (p),y
	ldy #160
	sta (p),y
re4_4:
	ldy #123
	sta (p),y
	ldy #122
	sta (p),y
	ldy #121
	sta (p),y
	ldy #120
	sta (p),y
re4_3:
	ldy #83
	sta (p),y
	ldy #82
	sta (p),y
	ldy #81
	sta (p),y
	ldy #80
	sta (p),y
re4_2:
	ldy #43
	sta (p),y
	ldy #42
	sta (p),y
	ldy #41
	sta (p),y
	ldy #40
	sta (p),y
re4_1:
	ldy #3
	sta (p),y
	ldy #2
	sta (p),y
	ldy #1
	sta (p),y
	ldy #0
	sta (p),y
	rts
ylo:
	.byte <(0*40)
	.byte <(1*40)
	.byte <(2*40)
	.byte <(3*40)
	.byte <(4*40)
	.byte <(5*40)
	.byte <(6*40)
	.byte <(7*40)
	.byte <(8*40)
	.byte <(9*40)
	.byte <(10*40)
	.byte <(11*40)
	.byte <(12*40)
	.byte <(13*40)
	.byte <(14*40)
	.byte <(15*40)
	.byte <(16*40)
	.byte <(17*40)
	.byte <(18*40)
	.byte <(19*40)
	.byte <(20*40)
	.byte <(21*40)
	.byte <(22*40)
	.byte <(23*40)
	.byte <(24*40)
	.byte <(25*40)
	.byte <(26*40)
	.byte <(27*40)
	.byte <(28*40)
	.byte <(29*40)
	.byte <(30*40)
	.byte <(31*40)
	.byte <(32*40)
	.byte <(33*40)
	.byte <(34*40)
	.byte <(35*40)
	.byte <(36*40)
	.byte <(37*40)
	.byte <(38*40)
	.byte <(39*40)
	.byte <(40*40)
	.byte <(41*40)
	.byte <(42*40)
	.byte <(43*40)
	.byte <(44*40)
	.byte <(45*40)
	.byte <(46*40)
	.byte <(47*40)
	.byte <(48*40)
	.byte <(49*40)
	.byte <(50*40)
	.byte <(51*40)
	.byte <(52*40)
	.byte <(53*40)
	.byte <(54*40)
	.byte <(55*40)
	.byte <(56*40)
	.byte <(57*40)
	.byte <(58*40)
	.byte <(59*40)
	.byte <(60*40)
	.byte <(61*40)
	.byte <(62*40)
	.byte <(63*40)
	.byte <(64*40)
	.byte <(65*40)
	.byte <(66*40)
	.byte <(67*40)
	.byte <(68*40)
	.byte <(69*40)
	.byte <(70*40)
	.byte <(71*40)
	.byte <(72*40)
	.byte <(73*40)
	.byte <(74*40)
	.byte <(75*40)
	.byte <(76*40)
	.byte <(77*40)
	.byte <(78*40)
	.byte <(79*40)
	.byte <(80*40)
	.byte <(81*40)
	.byte <(82*40)
	.byte <(83*40)
	.byte <(84*40)
	.byte <(85*40)
	.byte <(86*40)
	.byte <(87*40)
	.byte <(88*40)
	.byte <(89*40)
	.byte <(90*40)
	.byte <(91*40)
	.byte <(92*40)
	.byte <(93*40)
	.byte <(94*40)
	.byte <(95*40)
	.byte <(96*40)
	.byte <(97*40)
	.byte <(98*40)
	.byte <(99*40)
	.byte <(100*40)
	.byte <(101*40)
	.byte <(102*40)
	.byte <(103*40)
	.byte <(104*40)
	.byte <(105*40)
	.byte <(106*40)
	.byte <(107*40)
	.byte <(108*40)
	.byte <(109*40)
	.byte <(110*40)
	.byte <(111*40)
	.byte <(112*40)
	.byte <(113*40)
	.byte <(114*40)
	.byte <(115*40)
	.byte <(116*40)
	.byte <(117*40)
	.byte <(118*40)
	.byte <(119*40)
	.byte <(120*40)
	.byte <(121*40)
	.byte <(122*40)
	.byte <(123*40)
	.byte <(124*40)
	.byte <(125*40)
	.byte <(126*40)
	.byte <(127*40)
	.byte <(128*40)
	.byte <(129*40)
	.byte <(130*40)
	.byte <(131*40)
	.byte <(132*40)
	.byte <(133*40)
	.byte <(134*40)
	.byte <(135*40)
	.byte <(136*40)
	.byte <(137*40)
	.byte <(138*40)
	.byte <(139*40)
	.byte <(140*40)
	.byte <(141*40)
	.byte <(142*40)
	.byte <(143*40)
	.byte <(144*40)
	.byte <(145*40)
	.byte <(146*40)
	.byte <(147*40)
	.byte <(148*40)
	.byte <(149*40)
	.byte <(150*40)
	.byte <(151*40)
	.byte <(152*40)
	.byte <(153*40)
	.byte <(154*40)
	.byte <(155*40)
	.byte <(156*40)
	.byte <(157*40)
	.byte <(158*40)
	.byte <(159*40)
	.byte <(160*40)
	.byte <(161*40)
	.byte <(162*40)
	.byte <(163*40)
	.byte <(164*40)
	.byte <(165*40)
	.byte <(166*40)
	.byte <(167*40)
	.byte <(168*40)
	.byte <(169*40)
	.byte <(170*40)
	.byte <(171*40)
	.byte <(172*40)
	.byte <(173*40)
	.byte <(174*40)
	.byte <(175*40)
	.byte <(176*40)
	.byte <(177*40)
	.byte <(178*40)
	.byte <(179*40)
	.byte <(180*40)
	.byte <(181*40)
	.byte <(182*40)
	.byte <(183*40)
	.byte <(184*40)
	.byte <(185*40)
	.byte <(186*40)
	.byte <(187*40)
	.byte <(188*40)
	.byte <(189*40)
	.byte <(190*40)
	.byte <(191*40)
yhi:
	.byte >(0*40)
	.byte >(1*40)
	.byte >(2*40)
	.byte >(3*40)
	.byte >(4*40)
	.byte >(5*40)
	.byte >(6*40)
	.byte >(7*40)
	.byte >(8*40)
	.byte >(9*40)
	.byte >(10*40)
	.byte >(11*40)
	.byte >(12*40)
	.byte >(13*40)
	.byte >(14*40)
	.byte >(15*40)
	.byte >(16*40)
	.byte >(17*40)
	.byte >(18*40)
	.byte >(19*40)
	.byte >(20*40)
	.byte >(21*40)
	.byte >(22*40)
	.byte >(23*40)
	.byte >(24*40)
	.byte >(25*40)
	.byte >(26*40)
	.byte >(27*40)
	.byte >(28*40)
	.byte >(29*40)
	.byte >(30*40)
	.byte >(31*40)
	.byte >(32*40)
	.byte >(33*40)
	.byte >(34*40)
	.byte >(35*40)
	.byte >(36*40)
	.byte >(37*40)
	.byte >(38*40)
	.byte >(39*40)
	.byte >(40*40)
	.byte >(41*40)
	.byte >(42*40)
	.byte >(43*40)
	.byte >(44*40)
	.byte >(45*40)
	.byte >(46*40)
	.byte >(47*40)
	.byte >(48*40)
	.byte >(49*40)
	.byte >(50*40)
	.byte >(51*40)
	.byte >(52*40)
	.byte >(53*40)
	.byte >(54*40)
	.byte >(55*40)
	.byte >(56*40)
	.byte >(57*40)
	.byte >(58*40)
	.byte >(59*40)
	.byte >(60*40)
	.byte >(61*40)
	.byte >(62*40)
	.byte >(63*40)
	.byte >(64*40)
	.byte >(65*40)
	.byte >(66*40)
	.byte >(67*40)
	.byte >(68*40)
	.byte >(69*40)
	.byte >(70*40)
	.byte >(71*40)
	.byte >(72*40)
	.byte >(73*40)
	.byte >(74*40)
	.byte >(75*40)
	.byte >(76*40)
	.byte >(77*40)
	.byte >(78*40)
	.byte >(79*40)
	.byte >(80*40)
	.byte >(81*40)
	.byte >(82*40)
	.byte >(83*40)
	.byte >(84*40)
	.byte >(85*40)
	.byte >(86*40)
	.byte >(87*40)
	.byte >(88*40)
	.byte >(89*40)
	.byte >(90*40)
	.byte >(91*40)
	.byte >(92*40)
	.byte >(93*40)
	.byte >(94*40)
	.byte >(95*40)
	.byte >(96*40)
	.byte >(97*40)
	.byte >(98*40)
	.byte >(99*40)
	.byte >(100*40)
	.byte >(101*40)
	.byte >(102*40)
	.byte >(103*40)
	.byte >(104*40)
	.byte >(105*40)
	.byte >(106*40)
	.byte >(107*40)
	.byte >(108*40)
	.byte >(109*40)
	.byte >(110*40)
	.byte >(111*40)
	.byte >(112*40)
	.byte >(113*40)
	.byte >(114*40)
	.byte >(115*40)
	.byte >(116*40)
	.byte >(117*40)
	.byte >(118*40)
	.byte >(119*40)
	.byte >(120*40)
	.byte >(121*40)
	.byte >(122*40)
	.byte >(123*40)
	.byte >(124*40)
	.byte >(125*40)
	.byte >(126*40)
	.byte >(127*40)
	.byte >(128*40)
	.byte >(129*40)
	.byte >(130*40)
	.byte >(131*40)
	.byte >(132*40)
	.byte >(133*40)
	.byte >(134*40)
	.byte >(135*40)
	.byte >(136*40)
	.byte >(137*40)
	.byte >(138*40)
	.byte >(139*40)
	.byte >(140*40)
	.byte >(141*40)
	.byte >(142*40)
	.byte >(143*40)
	.byte >(144*40)
	.byte >(145*40)
	.byte >(146*40)
	.byte >(147*40)
	.byte >(148*40)
	.byte >(149*40)
	.byte >(150*40)
	.byte >(151*40)
	.byte >(152*40)
	.byte >(153*40)
	.byte >(154*40)
	.byte >(155*40)
	.byte >(156*40)
	.byte >(157*40)
	.byte >(158*40)
	.byte >(159*40)
	.byte >(160*40)
	.byte >(161*40)
	.byte >(162*40)
	.byte >(163*40)
	.byte >(164*40)
	.byte >(165*40)
	.byte >(166*40)
	.byte >(167*40)
	.byte >(168*40)
	.byte >(169*40)
	.byte >(170*40)
	.byte >(171*40)
	.byte >(172*40)
	.byte >(173*40)
	.byte >(174*40)
	.byte >(175*40)
	.byte >(176*40)
	.byte >(177*40)
	.byte >(178*40)
	.byte >(179*40)
	.byte >(180*40)
	.byte >(181*40)
	.byte >(182*40)
	.byte >(183*40)
	.byte >(184*40)
	.byte >(185*40)
	.byte >(186*40)
	.byte >(187*40)
	.byte >(188*40)
	.byte >(189*40)
	.byte >(190*40)
	.byte >(191*40)
;  a ray: steps of an eighth of a field until a wall. rx: 256 is a field; ry: 16 times that, so that its field stands in the high half.
;  rdep: steps, rside: 1 for a side that looks along y, 2 for the other stone, ru: where on the wall, 0 to 15
ray:	lda ry+1
	and #0xF0
	sta cell
	ldx #0
1:	inx
	clc
	lda rx
	adc dx
	sta rx
	lda rx+1
	adc dx+1
	sta rx+1
	ora cell
	tay
	lda maze,y
	bne 3f
	clc
	lda ry
	adc dy
	sta ry
	lda ry+1
	adc dy+1
	sta ry+1
	and #0xF0
	sta cell
	ora rx+1
	tay
	lda maze,y
	beq 1b
	ldy #1
	cmp #1
	beq 2f
	ldy #3
2:	sty rside
	stx rdep
	lda rx
	lsr
	lsr
	lsr
	lsr
	sta ru
	rts
3:	ldy #0
	cmp #1
	beq 4f
	ldy #2
4:	sty rside
	stx rdep
	lda ry+1
	and #15
	sta ru
	rts
;  40 columns of the maze, 36 rows up and 36 down from the middle; every column has a way of its own through the rows that need its colour.
;  rh: half the height, rc: colour, rm: colour of the joints between the stones
columns:
	ldx #39
1:	ldy rh,x
	tya
	asl
	tay
	lda base+1
	cmp #0x10
	beq 2f
	lda wall1-2,y
	sta p
	lda wall1-1,y
	sta p+1
	lda out1,y
	sta q
	lda out1+1,y
	sta q+1
	bne 3f
2:	lda wall0-2,y
	sta p
	lda wall0-1,y
	sta p+1
	lda out0,y
	sta q
	lda out0+1,y
	sta q+1
3:	jsr goq
	lda rc,x
	jsr gop
	dex
	bpl 1b
; the joints: at a quarter, a half and three quarters of the height
	ldx #39
4:	lda rh,x
	cmp #9
	bcc 9f
	lsr
	lsr
	sta t0
	lsr rh,x
	lda rh,x
	jsr joint
	lda t0
	jsr joint
	lda rh,x
	clc
	adc t0
	jsr joint
9:	dex
	bpl 4b
	rts
goq:	jmp (q)
gop:	jmp (p)
joint:	sta t1
	eor #0xFF
	clc
	adc #36			; 35 - row
	tay
	lda ylo,y
	clc
	adc base
	sta p
	lda yhi,y
	adc base+1
	sta p+1
	lda t1
	clc
	adc #36
	tay
	lda ylo,y
	clc
	adc base
	sta q
	lda yhi,y
	adc base+1
	sta q+1
	txa
	tay
	lda rm,x
	sta (p),y
	sta (q),y
	rts
w0_35:	sta 4096,x
	sta 6936,x
w0_34:	sta 4136,x
	sta 6896,x
w0_33:	sta 4176,x
	sta 6856,x
w0_32:	sta 4216,x
	sta 6816,x
w0_31:	sta 4256,x
	sta 6776,x
w0_30:	sta 4296,x
	sta 6736,x
w0_29:	sta 4336,x
	sta 6696,x
w0_28:	sta 4376,x
	sta 6656,x
w0_27:	sta 4416,x
	sta 6616,x
w0_26:	sta 4456,x
	sta 6576,x
w0_25:	sta 4496,x
	sta 6536,x
w0_24:	sta 4536,x
	sta 6496,x
w0_23:	sta 4576,x
	sta 6456,x
w0_22:	sta 4616,x
	sta 6416,x
w0_21:	sta 4656,x
	sta 6376,x
w0_20:	sta 4696,x
	sta 6336,x
w0_19:	sta 4736,x
	sta 6296,x
w0_18:	sta 4776,x
	sta 6256,x
w0_17:	sta 4816,x
	sta 6216,x
w0_16:	sta 4856,x
	sta 6176,x
w0_15:	sta 4896,x
	sta 6136,x
w0_14:	sta 4936,x
	sta 6096,x
w0_13:	sta 4976,x
	sta 6056,x
w0_12:	sta 5016,x
	sta 6016,x
w0_11:	sta 5056,x
	sta 5976,x
w0_10:	sta 5096,x
	sta 5936,x
w0_9:	sta 5136,x
	sta 5896,x
w0_8:	sta 5176,x
	sta 5856,x
w0_7:	sta 5216,x
	sta 5816,x
w0_6:	sta 5256,x
	sta 5776,x
w0_5:	sta 5296,x
	sta 5736,x
w0_4:	sta 5336,x
	sta 5696,x
w0_3:	sta 5376,x
	sta 5656,x
w0_2:	sta 5416,x
	sta 5616,x
w0_1:	sta 5456,x
	sta 5576,x
w0_0:	sta 5496,x
	sta 5536,x
	rts
o0_0:	lda #0
	sta 5496,x
	lda #0
	sta 5536,x
o0_1:	lda #0
	sta 5456,x
	lda #0
	sta 5576,x
o0_2:	lda #0
	sta 5416,x
	lda #0
	sta 5616,x
o0_3:	lda #0
	sta 5376,x
	lda #0
	sta 5656,x
o0_4:	lda #0
	sta 5336,x
	lda #0
	sta 5696,x
o0_5:	lda #0
	sta 5296,x
	lda #0
	sta 5736,x
o0_6:	lda #0
	sta 5256,x
	lda #0
	sta 5776,x
o0_7:	lda #0
	sta 5216,x
	lda #0
	sta 5816,x
o0_8:	lda #0
	sta 5176,x
	lda #17
	sta 5856,x
o0_9:	lda #0
	sta 5136,x
	lda #17
	sta 5896,x
o0_10:	lda #0
	sta 5096,x
	lda #17
	sta 5936,x
o0_11:	lda #0
	sta 5056,x
	lda #17
	sta 5976,x
o0_12:	lda #0
	sta 5016,x
	lda #17
	sta 6016,x
o0_13:	lda #0
	sta 4976,x
	lda #17
	sta 6056,x
o0_14:	lda #0
	sta 4936,x
	lda #17
	sta 6096,x
o0_15:	lda #0
	sta 4896,x
	lda #17
	sta 6136,x
o0_16:	lda #17
	sta 4856,x
	lda #34
	sta 6176,x
o0_17:	lda #17
	sta 4816,x
	lda #34
	sta 6216,x
o0_18:	lda #17
	sta 4776,x
	lda #34
	sta 6256,x
o0_19:	lda #17
	sta 4736,x
	lda #34
	sta 6296,x
o0_20:	lda #17
	sta 4696,x
	lda #34
	sta 6336,x
o0_21:	lda #17
	sta 4656,x
	lda #34
	sta 6376,x
o0_22:	lda #17
	sta 4616,x
	lda #34
	sta 6416,x
o0_23:	lda #17
	sta 4576,x
	lda #34
	sta 6456,x
o0_24:	lda #17
	sta 4536,x
	lda #51
	sta 6496,x
o0_25:	lda #17
	sta 4496,x
	lda #51
	sta 6536,x
o0_26:	lda #17
	sta 4456,x
	lda #51
	sta 6576,x
o0_27:	lda #17
	sta 4416,x
	lda #51
	sta 6616,x
o0_28:	lda #17
	sta 4376,x
	lda #51
	sta 6656,x
o0_29:	lda #17
	sta 4336,x
	lda #51
	sta 6696,x
o0_30:	lda #17
	sta 4296,x
	lda #51
	sta 6736,x
o0_31:	lda #17
	sta 4256,x
	lda #51
	sta 6776,x
o0_32:	lda #34
	sta 4216,x
	lda #68
	sta 6816,x
o0_33:	lda #34
	sta 4176,x
	lda #68
	sta 6856,x
o0_34:	lda #34
	sta 4136,x
	lda #68
	sta 6896,x
o0_35:	lda #34
	sta 4096,x
	lda #68
	sta 6936,x
o0_36:	rts
w1_35:	sta 8192,x
	sta 11032,x
w1_34:	sta 8232,x
	sta 10992,x
w1_33:	sta 8272,x
	sta 10952,x
w1_32:	sta 8312,x
	sta 10912,x
w1_31:	sta 8352,x
	sta 10872,x
w1_30:	sta 8392,x
	sta 10832,x
w1_29:	sta 8432,x
	sta 10792,x
w1_28:	sta 8472,x
	sta 10752,x
w1_27:	sta 8512,x
	sta 10712,x
w1_26:	sta 8552,x
	sta 10672,x
w1_25:	sta 8592,x
	sta 10632,x
w1_24:	sta 8632,x
	sta 10592,x
w1_23:	sta 8672,x
	sta 10552,x
w1_22:	sta 8712,x
	sta 10512,x
w1_21:	sta 8752,x
	sta 10472,x
w1_20:	sta 8792,x
	sta 10432,x
w1_19:	sta 8832,x
	sta 10392,x
w1_18:	sta 8872,x
	sta 10352,x
w1_17:	sta 8912,x
	sta 10312,x
w1_16:	sta 8952,x
	sta 10272,x
w1_15:	sta 8992,x
	sta 10232,x
w1_14:	sta 9032,x
	sta 10192,x
w1_13:	sta 9072,x
	sta 10152,x
w1_12:	sta 9112,x
	sta 10112,x
w1_11:	sta 9152,x
	sta 10072,x
w1_10:	sta 9192,x
	sta 10032,x
w1_9:	sta 9232,x
	sta 9992,x
w1_8:	sta 9272,x
	sta 9952,x
w1_7:	sta 9312,x
	sta 9912,x
w1_6:	sta 9352,x
	sta 9872,x
w1_5:	sta 9392,x
	sta 9832,x
w1_4:	sta 9432,x
	sta 9792,x
w1_3:	sta 9472,x
	sta 9752,x
w1_2:	sta 9512,x
	sta 9712,x
w1_1:	sta 9552,x
	sta 9672,x
w1_0:	sta 9592,x
	sta 9632,x
	rts
o1_0:	lda #0
	sta 9592,x
	lda #0
	sta 9632,x
o1_1:	lda #0
	sta 9552,x
	lda #0
	sta 9672,x
o1_2:	lda #0
	sta 9512,x
	lda #0
	sta 9712,x
o1_3:	lda #0
	sta 9472,x
	lda #0
	sta 9752,x
o1_4:	lda #0
	sta 9432,x
	lda #0
	sta 9792,x
o1_5:	lda #0
	sta 9392,x
	lda #0
	sta 9832,x
o1_6:	lda #0
	sta 9352,x
	lda #0
	sta 9872,x
o1_7:	lda #0
	sta 9312,x
	lda #0
	sta 9912,x
o1_8:	lda #0
	sta 9272,x
	lda #17
	sta 9952,x
o1_9:	lda #0
	sta 9232,x
	lda #17
	sta 9992,x
o1_10:	lda #0
	sta 9192,x
	lda #17
	sta 10032,x
o1_11:	lda #0
	sta 9152,x
	lda #17
	sta 10072,x
o1_12:	lda #0
	sta 9112,x
	lda #17
	sta 10112,x
o1_13:	lda #0
	sta 9072,x
	lda #17
	sta 10152,x
o1_14:	lda #0
	sta 9032,x
	lda #17
	sta 10192,x
o1_15:	lda #0
	sta 8992,x
	lda #17
	sta 10232,x
o1_16:	lda #17
	sta 8952,x
	lda #34
	sta 10272,x
o1_17:	lda #17
	sta 8912,x
	lda #34
	sta 10312,x
o1_18:	lda #17
	sta 8872,x
	lda #34
	sta 10352,x
o1_19:	lda #17
	sta 8832,x
	lda #34
	sta 10392,x
o1_20:	lda #17
	sta 8792,x
	lda #34
	sta 10432,x
o1_21:	lda #17
	sta 8752,x
	lda #34
	sta 10472,x
o1_22:	lda #17
	sta 8712,x
	lda #34
	sta 10512,x
o1_23:	lda #17
	sta 8672,x
	lda #34
	sta 10552,x
o1_24:	lda #17
	sta 8632,x
	lda #51
	sta 10592,x
o1_25:	lda #17
	sta 8592,x
	lda #51
	sta 10632,x
o1_26:	lda #17
	sta 8552,x
	lda #51
	sta 10672,x
o1_27:	lda #17
	sta 8512,x
	lda #51
	sta 10712,x
o1_28:	lda #17
	sta 8472,x
	lda #51
	sta 10752,x
o1_29:	lda #17
	sta 8432,x
	lda #51
	sta 10792,x
o1_30:	lda #17
	sta 8392,x
	lda #51
	sta 10832,x
o1_31:	lda #17
	sta 8352,x
	lda #51
	sta 10872,x
o1_32:	lda #34
	sta 8312,x
	lda #68
	sta 10912,x
o1_33:	lda #34
	sta 8272,x
	lda #68
	sta 10952,x
o1_34:	lda #34
	sta 8232,x
	lda #68
	sta 10992,x
o1_35:	lda #34
	sta 8192,x
	lda #68
	sta 11032,x
o1_36:	rts
wall0:	.short w0_0,w0_1,w0_2,w0_3,w0_4,w0_5,w0_6,w0_7,w0_8,w0_9,w0_10,w0_11,w0_12,w0_13,w0_14,w0_15,w0_16,w0_17,w0_18,w0_19,w0_20,w0_21,w0_22,w0_23,w0_24,w0_25,w0_26,w0_27,w0_28,w0_29,w0_30,w0_31,w0_32,w0_33,w0_34,w0_35
out0:	.short o0_0,o0_1,o0_2,o0_3,o0_4,o0_5,o0_6,o0_7,o0_8,o0_9,o0_10,o0_11,o0_12,o0_13,o0_14,o0_15,o0_16,o0_17,o0_18,o0_19,o0_20,o0_21,o0_22,o0_23,o0_24,o0_25,o0_26,o0_27,o0_28,o0_29,o0_30,o0_31,o0_32,o0_33,o0_34,o0_35,o0_36
wall1:	.short w1_0,w1_1,w1_2,w1_3,w1_4,w1_5,w1_6,w1_7,w1_8,w1_9,w1_10,w1_11,w1_12,w1_13,w1_14,w1_15,w1_16,w1_17,w1_18,w1_19,w1_20,w1_21,w1_22,w1_23,w1_24,w1_25,w1_26,w1_27,w1_28,w1_29,w1_30,w1_31,w1_32,w1_33,w1_34,w1_35
out1:	.short o1_0,o1_1,o1_2,o1_3,o1_4,o1_5,o1_6,o1_7,o1_8,o1_9,o1_10,o1_11,o1_12,o1_13,o1_14,o1_15,o1_16,o1_17,o1_18,o1_19,o1_20,o1_21,o1_22,o1_23,o1_24,o1_25,o1_26,o1_27,o1_28,o1_29,o1_30,o1_31,o1_32,o1_33,o1_34,o1_35,o1_36
;  the land: every line of the list gets one of two pictures, by how far it is
landlist:
	lda dl
	sta p
	lda dl+1
	sta p+1
	ldx #0
	ldy #1
1:	lda landlo,x
	sta (p),y
	iny
	lda landz,x
	clc
	adc rq
	and #16
	beq 2f
	lda #10
	clc
2:	adc landhi,x
	sta (p),y
	iny
	iny
	bne 3f
	inc p+1
3:	inx
	cpx #64
	bne 1b
	rts
landlo:	.byte 16,56,96,136,176,216,0,40,80,120,160,200,240,24,64,104,144,184,224,8,48,88,128,168,208,248,32,72,112,152,192,232,16,56,96,136,176,216,0,40,80,120,160,200,240,24,64,104,144,184,224,8,48,88,128,168,208,248,32,72,112,152,192,232
landhi:	.byte 16,16,16,16,16,16,17,17,17,17,17,17,17,18,18,18,18,18,18,19,19,19,19,19,19,19,20,20,20,20,20,20,21,21,21,21,21,21,22,22,22,22,22,22,22,23,23,23,23,23,23,24,24,24,24,24,24,24,25,25,25,25,25,25
;  the road: from the nearest line the middle moves more and more. Two lines each show one of four pictures, moved by whole bytes
roadmid:
	lda #0
	sta xd
	sta xd+1
	sta rcx
	sta rcx+1
	lda #24
	sta xx			; middle in double points, 16 bits after the point in rcx
	ldx #43
1:	ldy #0
	lda xd+1
	bpl 2f
	dey
2:	clc
	lda rcx
	adc xd
	sta rcx
	lda rcx+1
	adc xd+1
	sta rcx+1
	tya
	adc xx
	sta xx
	bpl 3f
	lda #0
	beq 4f
3:	cmp #48
	bcc 4f
	lda #47
4:	sta mid,x
	clc
	lda xd
	adc rbend
	sta xd
	lda xd+1
	adc rbend+1
	sta xd+1
	dex
	bpl 1b
	rts
roadlist:
	clc
	lda dl
	adc #<(43*6)
	sta p
	lda dl+1
	adc #>(43*6)
	sta p+1
	ldx #43
1:	lda mid,x
	lsr
	adc #0			; odd: the picture that is one to the right, a byte further left
	sta t1			; bytes to move
	lda roadz,x
	clc
	adc rq
	and #16
	beq 2f
	lda #0x16
2:	sta t2
	ldy #1
	lda rowl,x
	ora t1
	sta (p),y
	ldy #4
	sta (p),y
	lda mid,x
	lsr
	lda rowh,x
	bcc 3f
	adc #0x0A
	clc
3:	adc t2
	ldy #2
	sta (p),y
	ldy #5
	sta (p),y
	lda #0x4E		; no change of figures here yet
	ldy #3
	sta (p),y
	sec
	lda p
	sbc #6
	sta p
	bcs 4f
	dec p+1
4:	dex
	bpl 1b
	rts
rowl:	.byte 0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192,0,64,128,192
rowh:	.byte 16,16,16,16,17,17,17,17,18,18,18,18,19,19,19,19,20,20,20,20,21,21,21,21,22,22,22,22,23,23,23,23,24,24,24,24,25,25,25,25,26,26,26,26
; the last bytes of the cartridge. FF at BFFD: start at once, without the console's own title
	.section .vec,"a",@progbits
	.zero 21
	.byte 0xFF
	.short start
