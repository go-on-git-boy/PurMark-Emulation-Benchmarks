;  the chips of the GameTank: start, picture interrupt, sound processor, blitter, and the loops that must be fast
	.globl ticks,pend,dma,bank,beat,bx,by,bw,bh,bc,rq,mx,rbend,rdep,rside,ru,dx,dy,rx,ry,src,dst
	.globl wb,fill,spr,quad,flip,land,landgen,road,ray,walls,row32,bars,rh,rt,mid,sound,quiet
	.globl snd_rst
BANK=0x2005
DMA=0x2007
VX=0x4000
VY=0x4001
GX=0x4002
GY=0x4003
WD=0x4004
HT=0x4005
GO=0x4006
COL=0x4007
SND=0x3000
	.section .zp.bss,"aw",@nobits
ticks:	.zero 2
pend:	.zero 1
dma:	.zero 1
bank:	.zero 1
beat:	.zero 1
busy:	.zero 1
bx:	.zero 1
by:	.zero 1
bw:	.zero 1
bh:	.zero 1
bc:	.zero 1
rq:	.zero 1
mx:	.zero 1
rbend:	.zero 2
rdep:	.zero 1
rside:	.zero 1
ru:	.zero 1
cell:	.zero 1
dx:	.zero 2
dy:	.zero 2
rx:	.zero 2
ry:	.zero 2
src:	.zero 2
dst:	.zero 2
xd:	.zero 2
xx:	.zero 2
t0:	.zero 1
t1:	.zero 1
t2:	.zero 1
	.section .bss,"aw",@nobits
rh:	.zero 128
rt:	.zero 128
mid:	.zero 60
	.section .text,"ax",@progbits
start:	sei
	cld
	ldx #0xFF
	txs
	stz 0x2006		;  sound processor stands still
	stz BANK
	inx
	txa
.La60:	sta 0,x
	inx
	bne .La60
	ldy #2			;  memory from 0200 to 1FFF
	sty 1
.L31_1:	sta (0),y
	iny
	bne .L31_1
	inc 1
	ldx 1
	cpx #0x20
	bne .L31_1
	stz 0
	stz 1
	stz 0x200
	stz 0x201
	stz __rc0
	lda #0x20
	sta __rc0+1
	lda #0x38
	sta bank		;  the sides cut off
	sta BANK
	lda #1|4|16|64
	sta dma
	sta DMA
	stz GO
	cli
	jsr main
.La88:	bra .La88
;  the picture has ended
nmi:	pha
	inc ticks
	bne .La94
	inc ticks+1
.La94:	lda pend
	beq .L32_1
	stz pend
	lda dma		;  show the new picture, draw into the other
	eor #2
	sta dma
	sta DMA
	lda bank
	eor #8
	sta bank
	sta BANK
.L32_1:	lda beat
	beq .L32_9
	phx
	jsr music
	plx
.L32_9:	pla
	rti
irq:	stz GO			;  the blitter is ready
	stz busy
	rti
music:	lda ticks
	and #7
	bne .L34_1
	lda ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda tunel,x
	sta SND+f0
	lda tuneh,x
	sta SND+f0+1
	lda #40
	sta SND+v0
	txa
	lsr
	bcs .L34_2
	lsr
	tax
	lda bassl,x
	sta SND+f1
	lda bassh,x
	sta SND+f1+1
	lda #44
	sta SND+v1
	rts
.L34_2:	lda #24
	sta SND+v2
	rts
.L34_1:	lda SND+v0
	beq .La149
	dec SND+v0
	dec SND+v0
.La149:	lda SND+v1
	beq .La153
	dec SND+v1
	dec SND+v1
.La153:	lda SND+v2
	beq .La158
	sec
	sbc #6
	sta SND+v2
.La158:	rts
quiet:	stz beat
	stz SND+v0
	stz SND+v1
	stz SND+v2
	rts
;  the sound processor gets its program and starts
sound:	stz 0x2006
	ldx #0
.La167:	lda __ACP_LOAD__,x
	sta SND+0x200,x
	inx
	bne .La167
.La171:	stz SND,x
	inx
	bne .La171
	lda #<acstart
	sta SND+0xFFC
	lda #>acstart
	sta SND+0xFFD
	lda #<acirq
	sta SND+0xFFE
	lda #>acirq
	sta SND+0xFFF
	lda #<acnmi
	sta SND+0xFFA
	lda #>acnmi
	sta SND+0xFFB
snd_rst:
	stz 0x2000
	lda #0xFF
	sta 0x2006
	rts
	.section .acp,"ax",@progbits
f0=0
f1=2
p0=4
p1=6
v0=8
v1=9
v2=10
ns=12
ac=14
acstart:
	sei
	ldx #0xFF
	txs
	lda #1
	sta ns
	cli
.La208:	wai
	bra .La208
acnmi:	rti
acirq:	clc
	lda p0
	adc f0
	sta p0
	lda p0+1
	adc f0+1
	sta p0+1
	clc
	lda p1
	adc f1
	sta p1
	lda p1+1
	adc f1+1
	sta p1+1
	lda #128
	bit p0+1
	bmi .La231
	sec
	sbc v0
	bra .L40_1
.La231:	clc
	adc v0
.L40_1:	bit p1+1
	bmi .La238
	sec
	sbc v1
	bra .L40_2
.La238:	clc
	adc v1
.L40_2:	sta ac
	lsr ns+1
	ror ns
	bcc .L40_3
	lda ns+1
	eor #0xB4
	sta ns+1
	lda ac
	clc
	adc v2
	sta 0x8000
	rti
.L40_3:	lda ac
	sta 0x8000
	rti
	.section .text,"ax",@progbits
wb:
.La257:	lda busy
	bne .La257
	rts
;  a rectangle of one colour: bx by bw bh, bc is the colour turned over
fill:
.Lr10:	lda busy
	bne .Lr10
	lda dma
	ora #8
	sta DMA
	lda bx
	sta VX
	lda by
	sta VY
	lda bw
	sta WD
	lda bh
	sta HT
	lda bc
	sta COL
	lda #1
	sta busy
	sta GO
	rts
;  the full width of 128 is more than one rectangle can be
bars:
.Lr12:	lda busy
	bne .Lr12
	lda dma
	ora #8
	sta DMA
	stz VX
	lda by
	sta VY
	lda #127
	sta WD
	lda bh
	sta HT
	lda bc
	sta COL
	lda #1
	sta busy
	sta GO
.Lr14:	lda busy
	bne .Lr14
	lda #127
	sta VX
	lda by
	sta VY
	lda #1
	sta WD
	lda bh
	sta HT
	lda #1
	sta busy
	sta GO
	rts
;  picture a of sprite page 0 at bx, by
spr:	tax
.Lr17:	lda busy
	bne .Lr17
	lda dma
	sta DMA
	lda bank
	sta BANK
	lda bx
	sta VX
	lda by
	sta VY
	lda itx,x
	sta GX
	lda ity,x
	sta GY
	lda itw,x
	sta WD
	lda ith,x
	sta HT
	lda #1
	sta busy
	sta GO
	rts
;  opens quarter a of the sprite page that is in bank for the processor
quad:	tax
.Lr20:	lda busy
	bne .Lr20
	lda bank
	sta BANK
	lda dma
	sta DMA
	lda #0xF0
	sta VX
	sta VY
	txa
	lsr
	ror
	sta GX
	txa
	lsr
	lsr
	ror
	sta GY
	lda #1
	sta WD
	sta HT
	lda #1
	sta busy
	sta GO
.Lr22:	lda busy
	bne .Lr22
	lda dma
	and #255-1
	sta DMA
	rts
flip:
.Lr23:	lda busy
	bne .Lr23
	lda #1
	sta pend
.La375:	lda pend
	bne .La375
	rts
;  the land: 58 lines from 70, each from one of two pictures on sprite page 1
land:
.Lr24:	lda busy
	bne .Lr24
	lda dma
	ora #128
	sta DMA
	lda bank
	ora #1
	sta BANK
	ldx #57
.L47_1:	lda landz,x
	clc
	adc rq
	and #16
	asl
	asl
	asl
	sta t0			;  128: the second picture
	txa
	clc
	adc t0
	tay
.Lr25:	lda busy
	bne .Lr25
	stz VX
	stz GX
	sty GY
	txa
	clc
	adc #70
	sta VY
	lda #127
	sta WD
	lda #1
	sta HT
	sta busy
	sta GO
.Lr26:	lda busy
	bne .Lr26
	lda #127
	sta VX
	sta GX
	lda #1
	sta WD
	sta busy
	sta GO
	dex
	bpl .L47_1
.Lr27:	lda busy
	bne .Lr27
	lda bank
	sta BANK
	rts
;  one line of the land, a: number, colours in bc and bc+1 (rq), to dst
landgen:
	tax
	lda lands,x
	sta t0
	lda landsh,x
	sta t1
	;  right half counts up from the middle, left half is its mirror with the other colour
	stz xd
	stz xd+1
	ldx #0
.L48_1:	clc
	lda xd
	adc t0
	sta xd
	lda xd+1
	adc t1
	sta xd+1
	lsr
	bcs .L48_2
	lda bc
	ldy rq
	bra .L48_3
.L48_2:	lda rq
	ldy bc
.L48_3:	sty t2
	pha
	txa
	ora #64
	tay
	pla
	sta (dst),y
	txa
	eor #63
	tay
	lda t2
	sta (dst),y
	inx
	cpx #64
	bne .L48_1
	rts
row32:	ldy #31
.La474:	lda (src),y
	sta (dst),y
	dey
	bpl .La474
	rts
;  the road: 60 lines from 68, from below: grass, edge, road, middle
road:	stz xd
	stz xd+1
	stz xx
	lda #63
	sta xx+1
	ldx #59
.L50_1:	ldy #0
	clc
	lda xx
	adc xd
	sta xx
	lda xx+1
	adc xd+1
	sta xx+1
	sta mid,x
	clc
	lda xd
	adc rbend
	sta xd
	lda xd+1
	adc rbend+1
	sta xd+1
	lda roadz,x
	clc
	adc rq
	sta t0
	and #16
	beq .La509
	ldy #1
.La509:
.Lr29:	lda busy
	bne .Lr29
	lda dma
	ora #8
	sta DMA
	stz VX
	txa
	clc
	adc #68
	sta by
	sta VY
	lda #127
	sta WD
	lda #1
	sta HT
	lda grassc,y
	sta COL
	lda #1
	sta busy
	sta GO
	lda roade,x		;  edge: road and its width on both sides
	clc
	adc roadw,x
	sta t1
	asl
	sta t2
	lda mid,x
	sec
	sbc t1
.Lr31:	lda busy
	bne .Lr31
	lda mid,x
	sec
	sbc t1
	sta VX
	lda by
	sta VY
	lda t2
	cmp #127
	bcc .La551
	lda #127
.La551:	sta WD
	lda t0
	and #8
	lsr
	lsr
	lsr
	tay
	lda edgec,y
	sta COL
	lda #1
	sta busy
	sta GO
	lda mid,x
	sec
	sbc roadw,x
	sta t1
	lda roadw,x
	asl
	sta t2
.Lr33:	lda busy
	bne .Lr33
	lda t1
	sta VX
	lda by
	sta VY
	lda t2
	sta WD
	lda roadc,y
	sta COL
	lda #1
	sta busy
	sta GO
	cpy #0
	beq .L50_5
	lda roade,x
	lsr
	sta t1
	lda mid,x
	sec
	sbc t1
	sta t1
.Lr35:	lda busy
	bne .Lr35
	lda t1
	sta VX
	lda by
	sta VY
	lda roade,x
	sta WD
	lda #<~0x07
	sta COL
	lda #1
	sta busy
	sta GO
.L50_5:
.Lr37:	lda busy
	bne .Lr37
	lda #127
	sta VX
	lda by
	sta VY
	lda #1
	sta WD
	lda t0
	and #16
	beq .La618
	lda #1
.La618:	tay
	lda grassc,y
	sta COL
	lda #1
	sta busy
	sta GO
	dex
	bmi .La627
	jmp .L50_1
.La627:	rts
grassc:	.byte <~0xFB,<~0xFA
edgec:	.byte <~0x07,<~0x5B
roadc:	.byte <~0x02,<~0x03
;  a ray: steps of an eighth of a field until a wall. rx: 256 is a field; ry: 16 times that, so that its field stands in the high half.
;  rdep: steps, rside: 1 for a side that looks along y, 2 for the other stone, ru: where on the wall, 0 to 31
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
	sta ru
	rts
3:	ldy #0
	cmp #1
	beq 4f
	ldy #2
4:	sty rside
	stx rdep
	lda ry
	asl
	lda ry+1
	rol
	and #31
	sta ru
	rts
;  128 columns of wall: rh half the height, rt the sort (times 32) and the place on the stones (0 to 31)
walls:	ldx #127
.L55_1:	lda rt,x
	lsr
	lsr
	lsr
	lsr
	lsr
	tay
	lda rh,x
	clc
	adc sort48,y
	dec
	tay
.Lr42:	lda busy
	bne .Lr42
	lda dma
	ora #128
	sta DMA
	lda bank
	ora wpage,y
	sta BANK
	lda rt,x
	and #31
	clc
	adc wx,y
	sta GX
	lda wyy,y
	sta GY
	stx VX
	lda #66
	sec
	sbc rh,x
	sta VY
	lda #1
	sta WD
	lda rh,x
	asl
	sta HT
	lda #1
	sta busy
	sta GO
	dex
	bpl .L55_1
.Lr44:	lda busy
	bne .Lr44
	lda bank
	sta BANK
	rts
sort48:	.byte 0,48,96,144
	.section .vec,"a",@progbits
	.short nmi,start,irq

