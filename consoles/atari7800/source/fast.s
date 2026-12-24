;  start, the interrupts of the picture and the fast building of object lists
	.globl ticks,sx,sy,sl,sh,sw,zn,rq,rdep,rside,ru,wrow,beat,bn,base,rbend,dx,dy,rx,ry
	.globl first,zend,rh,rt,mid,bgs,wait,wipe,landlist,roadlist,ray,wallrow,sprite,slice,begin_strips,end_strips,quiet
BACK=0x20
WSYNC=0x24
CHARB=0x34
CTRL=0x3C
DLL=0x1800
DLS=0x1980
PICS=0xC0
ROADW=36
stlo=0x2200
sthi=0x2240
	.section .zp.bss,"aw",@nobits
ticks:	.zero 2
sx:	.zero 1
sy:	.zero 1
sl:	.zero 1
sh:	.zero 1
sw:	.zero 1
zn:	.zero 1
rq:	.zero 1
rdep:	.zero 1
rside:	.zero 1
ru:	.zero 1
cell:	.zero 1
wrow:	.zero 1
beat:	.zero 1
bn:	.zero 1
base:	.zero 2
rbend:	.zero 2
dx:	.zero 2
dy:	.zero 2
rx:	.zero 2
ry:	.zero 2
stage:	.zero 1
p:	.zero 2
q:	.zero 2
t0:	.zero 1
t1:	.zero 1
t2:	.zero 1
xd:	.zero 2
xx:	.zero 3
	.section .bss,"aw",@nobits
zend:	.zero 44
rh:	.zero 40
rt:	.zero 40
mid:	.zero 44
bgs:	.zero 4
	.section .text,"ax",@progbits
start:	sei
	cld
	lda #7
	sta 0x01			;  stay in the 7800's own mode
	lda #0x60
	sta CTRL
	lda #0
	sta 0x38
	ldx #0xFF
	txs
	ldx #0x40
	lda #0
.La61:	sta 0,x
	inx
	bne .La61
.La64:	sta 0x1800,x
	sta 0x1900,x
	sta 0x1A00,x
	sta 0x1B00,x
	sta 0x1C00,x
	sta 0x1D00,x
	sta 0x1E00,x
	sta 0x1F00,x
	sta 0x2200,x
	sta 0x2300,x
	sta 0x2400,x
	sta 0x2500,x
	sta 0x2600,x
	sta 0x2700,x
	inx
	bne .La64
	lda #0x00
	sta __rc0
	lda #0x28
	sta __rc0+1
	lda #>first		;  a list that is empty, with the interrupt that counts pictures
	sta 0x2C
	lda #<first
	sta 0x30
	lda #>0xB000
	sta CHARB
	lda #2
	sta beat
.La92:	bit 0x28			;  wait for the end of a picture, then on
	bmi .La92
.La94:	bit 0x28
	bpl .La94
	lda #0x40
	sta CTRL
	jmp main
first:
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x0F,0x8F,0xFE
	.byte 0x80,0x8F,0xFE,0x0F,0x8F,0xFE,0x0F,0x8F,0xFE,0x0F,0x8F,0xFE
	.section .empty,"a",@progbits
empty:	.byte 0,0		; at 8FFE
	.section .text,"ax",@progbits
;  the end of a strip with the flag: 0: scene begins, 1: horizon, last: end of the picture
nmi:	pha
	txa
	pha
	tya
	pha
	cld
	bit 0x28
	ldx stage
	inc stage
	lda beat
	and #2
	bne last		;  nothing is shown now: every interrupt is the last one
	cpx #0
	bne .L36_1
	ldy bgs+3
	lda bgs
	sta WSYNC
	sta BACK
	sty CTRL
	cpy #0x43		;  pages with letters: just this one interrupt
	beq last
	lda #>0xA000		;  signs of the maze
	sta CHARB
	jmp out
.L36_1:	cpx #1
	bne last
	lda bgs+1
	beq last
	sta WSYNC
	sta BACK
	jmp out
last:	lda #0
	sta stage
	sta BACK
	lda beat
	and #2
	bne .L37_2
	lda #0x43
	sta CTRL
	lda #>0xB000
	sta CHARB
.L37_2:	inc ticks
	bne .La162
	inc ticks+1
.La162:	lda beat
	lsr
	bcc out
	lda ticks
	and #7
	beq .L37_3
	cmp #4
	bne out
	lda #0
	sta 0x1A
	jmp out
.L37_3:	lda ticks
	lsr
	lsr
	lsr
	and #31
	tax
	lda tunec,x
	sta 0x15
	lda tunef,x
	sta 0x17
	lda #5
	sta 0x19
	txa
	and #1
	beq .La195
	lda #8			;  a hiss
	sta 0x16
	lda #2
	sta 0x18
	lda #3
	sta 0x1A
	jmp out
.La195:	txa
	lsr
	lsr
	tay
	lda #6
	sta 0x16
	lda bassf,y
	sta 0x18
	lda #6
	sta 0x1A
out:	pla
	tay
	pla
	tax
	pla
irq:	rti
wait:	lda ticks
.La212:	cmp ticks
	beq .La212
	rts
quiet:	lda #0
	sta 0x19
	sta 0x1A
	rts
wipe:	lda #0
	ldy bn
.La221:	dey
	sta (base),y
	bne .La221
	rts
;  every strip starts empty (zn strips)
begin_strips:
	lda #<DLS
	sta p
	lda #>DLS
	sta p+1
	ldx #0
.Lbs:	lda p
	sta stlo,x
	clc
	adc stride
	sta p
	lda p+1
	sta sthi,x
	adc #0
	sta p+1
	inx
	cpx zn
	bne .Lbs
	ldx zn
	lda #0
.La229:	dex
	sta zend,x
	bne .La229
	rts
;  p: list of strip x
place:	lda stlo,x
	sta p
	lda sthi,x
	sta p+1
	rts
;  ends every list
end_strips:
	lda #<DLS
	sta p
	lda #>DLS
	sta p+1
	ldx #0
.L46_1:	ldy zend,x
	iny
	lda #0
	sta (p),y
	clc
	lda p
	adc stride
	sta p
	bcc .La281
	inc p+1
.La281:	inx
	cpx zn
	bne .L46_1
	rts
;  an object into strip x: sl low part of the picture's place, a: high part
one:	sta sh
	cpx zn
	bcs .L47_2
	jsr place
	lda zend,x
	tay
	clc
	adc #6
	cmp stride
	beq .La297
	bcs .L47_2
.La297:	lda sl
	sta (p),y
	iny
	lda sw
	sta (p),y
	iny
	lda sh
	sta (p),y
	iny
	lda sx
	sta (p),y
	iny
	tya
	sta zend,x
.L47_2:	rts
;  an object of 16 lines at sx, sy: in one strip or two. Where it has no lines MARIA reads empty places
sprite:
	lda sy
	lsr
	lsr
	lsr
	lsr
	tax
	lda sy
	and #15
	clc
	adc #PICS
	jsr one
	lda sy
	and #15
	beq .L48_1
	inx
	clc
	adc #PICS-16
	jmp one
.L48_1:	rts
;  an object of rside lines in strips of 2, the first is sy. The picture stands at the top of its 16 lines
slice:	ldx sy
	lda #PICS+14
.L49_1:	pha
	jsr one
	pla
	sec
	sbc #2
	inx
	dec rside
	dec rside
	bne .L49_1
	rts
;  the land: every line gets one of two lists that are in the cartridge
landlist:
	lda base
	sta p
	lda base+1
	sta p+1
	ldx #0
	ldy #1
.L50_1:	lda landz,x
	clc
	adc rq
	and #16
	beq .La360
	lda #64
.La360:	sta t0
	txa
	ora t0
	sty t1
	tay
	lda landdhi,y
	sta t2
	lda landdlo,y
	ldy t1
	iny
	sta (p),y
	dey
	lda t2
	sta (p),y
	iny
	iny
	iny
	bne .La379
	inc p+1
.La379:	inx
	cpx #64
	bne .L50_1
	rts
;  the road: 44 strips of 2 lines, each with grass, road and room for objects
roadlist:
	lda #0
	sta xd
	sta xd+1
	sta xx
	sta xx+1
	lda #80
	sta xx+2
	clc
	lda base
	adc #<(43*3)
	sta q
	lda base+1
	adc #>(43*3)
	sta q+1
	lda #<(DLS+43*ROADW)
	sta p
	lda #>(DLS+43*ROADW)
	sta p+1
	ldx #43
.L51_1:	ldy #0
	lda xd+1
	bpl .La408
	dey
.La408:	clc
	lda xx
	adc xd
	sta xx
	lda xx+1
	adc xd+1
	sta xx+1
	tya
	adc xx+2
	sta xx+2
	sta mid,x
	clc
	lda xd
	adc rbend
	sta xd
	lda xd+1
	adc rbend+1
	sta xd+1
	ldy #0
	lda #<0x9800
	sta (p),y
	ldy #4
	sta (p),y
	ldy #1
	lda #0x60|12		;  grass
	sta (p),y
	ldy #5
	sta (p),y
	ldy #2
	lda #>0x9800
	sta (p),y
	ldy #6
	sta (p),y
	ldy #3
	lda #0
	sta (p),y
	ldy #7
	lda #80
	sta (p),y
	lda roadz,x
	clc
	adc rq
	sta t0
	and #8
	beq .La454
	lda #44
.La454:	sta t1
	txa
	clc
	adc t1
	sty t2
	tay
	lda roadlo,y
	ldy #8
	sta (p),y
	txa
	clc
	adc t1
	tay
	lda roadhi,y
	ldy #10
	sta (p),y
	lda roadwb,x
	sta t1			;  bytes
	lda #32
	sec
	sbc t1
	and #31
	ora #0x40
	ldy #9
	sta (p),y
	asl t1			;  2 points a byte to the left of the middle
	lda mid,x
	sec
	sbc t1
	ldy #11
	sta (p),y
	lda #12
	sta zend,x
	ldy #1			;  with the light grass or without
	lda t0
	and #16
	lsr
	clc
	adc p
	pha
	lda p+1
	adc #0
	sta (q),y
	iny
	pla
	sta (q),y
	sec
	lda q
	sbc #3
	sta q
	bcs .La507
	dec q+1
	sec
.La507:	lda p
	sbc #ROADW
	sta p
	bcs .La512
	dec p+1
.La512:	dex
	bmi .La515
	jmp .L51_1
.La515:	rts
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
;  one row of signs of the maze at base: wrow lines from the middle, bn 0 above, 8 below
wallrow:
	ldy #39
	lda bn
	lsr
	lsr
	lsr
	clc
	adc #64
	sta t0
.L53_1:	lda rh,y
	sec
	sbc wrow
	beq .L53_4
	bcc .L53_4
	cmp #8
	bcc .La577
	lda #8
	clc
.La577:	adc bn
	adc rt,y
	sec
	sbc #1
	sta (base),y
	dey
	bpl .L53_1
	rts
.L53_4:	lda t0
	sta (base),y
	dey
	bpl .L53_1
	rts
	.section .vec,"a",@progbits
	.byte 0xFF,0x47
	.short nmi,start,irq

	.section .pics,"a",@progbits
	.incbin "pics.bin"
