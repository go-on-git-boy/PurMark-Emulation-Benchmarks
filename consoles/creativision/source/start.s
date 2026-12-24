;  CreatiVision: header, start and the fast drawing. No interrupts: the picture counter reads the video chip's status register.
	.globl tick,va,vn,vp,b8,dx,dy,rx,ry,rdep,rtyp,cl,cr,cm,cg,ck8,wrow
	.globl poll,vaddr,vcopy,vfill,land,landline,roadrow,ray,wallrow,vput,note,rh,rt,start,rb
VDATA=0x3000
VCTL=0x3001
VSTAT=0x2001
	.section .zp.bss,"aw",@nobits
tick:	.zero 2
va:	.zero 2
vn:	.zero 1
vp:	.zero 2
b8:	.zero 8
dx:	.zero 2
dy:	.zero 2
rx:	.zero 2
ry:	.zero 2
rdep:	.zero 1
rtyp:	.zero 1
cl:	.zero 4
cr:	.zero 4
cm:	.zero 4
cg:	.zero 4
ck8:	.zero 4
wrow:	.zero 1
t0:	.zero 1
t1:	.zero 1
save:	.zero 8
	.section .bss,"aw",@nobits
rb:	.zero 128
rh=rb
rt=rb+32
	.section .setup,"a",@progbits
	.short start,irq
	.zero 4
	.byte 2,0xC2,6,0xFF,3,0x36,7,1
	.zero 4
	.short 0xF808		;  reset: back to the console's own start
	.short irq
	.section .order,"a",@progbits
	.byte 0xA5,0x62,0x18,0x69
	.section .text,"ax",@progbits
irq:	rti
start:	sei
	cld
	ldx #0xFF
	txs
	inx
	txa
.La52:	sta 0,x
	sta 0x200,x
	sta 0x300,x
	inx
	bne .La52
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc0+1
	ldx #15
.La62:	lda regs,x
	sta VCTL
	dex
	bpl .La62
	jsr main
.La67:	jmp .La67
regs:	.byte 0x87,1,0x86,7,0x85,0x36,0x84,3,0x83,0xFF,0x82,6,0x81,0xC2,0x80,2
poll:	bit VSTAT
	bpl .L25_2
	inc tick
	bne .L25_1
	inc tick+1
.L25_1:	jmp sound
.L25_2:	rts
vaddr:	jsr poll
	lda va
	sta VCTL
	lda va+1
	sta VCTL
	rts
vput:	lda va
	sta VCTL
	lda va+1
	sta VCTL
	lda b8
	nop
	sta VDATA
	rts
vcopy:	ldy #0
.La91:	lda (vp),y
	sta VDATA
	iny
	cpy vn
	bne .La91
	rts
vfill:	ldx vn
	lda b8
.La99:	sta VDATA
	nop
	nop
	nop
	dex
	bne .La99
	rts
land:	ldy #32
.La107:
	lda b8+0
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+1
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+2
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+3
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+4
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+5
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+6
	sta VDATA
	nop
	nop
	nop
	nop
	lda b8+7
	sta VDATA
	nop
	nop
	nop
	nop
	dey
	bne .La107
	rts
;  32 signs of one line of land: the colour changes every time dx, counted up for every point, runs over
landline:
	ldx #15			;  from the middle to both edges
	ldy #16
	lda #0
	sta t0			;  fraction
	sta save		;  colour now, 0 or 1
	lda dx			;  the first half point
	lsr
	sta t0
.L31_1:	lda #8
	sta save+1
	lda dx
	clc
.L31_2:	lda t0
	adc dx
	sta t0
	lda save
	adc dx+1
	sta save
	lsr
	ror save+2		;  left half: lowest point first
	lda save
	lsr
	rol save+3
	clc
	dec save+1
	bne .L31_2
	lda save+2
	eor #0xFF
	sta rb,x
	lda save+3
	sta rb,y
	iny
	dex
	bpl .L31_1
	rts
;  one row of the road: first the colours of 4 pairs of lines in 32 columns, then out
roadrow:
	ldy #0
.L32_1:	sty t0
	tya
	tax
	lda cl,y		;  columns of grass
	sta t1
	beq .L32_3
	lda cg,y
.L32_2:	sta rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne .L32_2
.L32_3:	lda ck8,y
	sta rb,x
	inx
	inx
	inx
	inx
	lda cr,y
	clc
	sbc cl,y		;  road
	sta t1
	beq .L32_5
	bmi .L32_5
	lda #0xFE
.L32_4:	sta rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne .L32_4
.L32_5:	lda ck8,y
	sta rb,x
	inx
	inx
	inx
	inx
	lda #31
	sec
	sbc cr,y
	beq .L32_7
	sta t1
	lda cg,y
.L32_6:	sta rb,x
	inx
	inx
	inx
	inx
	dec t1
	bne .L32_6
.L32_7:	iny
	cpy #4
	bne .L32_1
	ldx #0
.L32_8:	lda rb,x
	sta VDATA
	inx
	nop
	nop
	nop
	nop
	nop
	sta VDATA
	cpx #128
	bne .L32_8
	jmp poll
;  a ray: steps of an eighth of a field until a wall. rx: 256 is a field; ry: 16 times that, so that its field stands in the high half
ray:	lda ry+1
	and #0xF0
	sta t0
	ldx #0
1:	inx
	clc
	lda rx
	adc dx
	sta rx
	lda rx+1
	adc dx+1
	sta rx+1
	ora t0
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
	sta t0
	ora rx+1
	tay
	lda maze,y
	beq 1b
	ldy #0x90
	.byte 0x2C
3:	ldy #0x80
	stx rdep
	cmp #1
	beq 4f
	tax
	tya
	ora #0x20
	tay
4:	sty rtyp
	rts
;  one row of the maze: from the height of the wall in every column
wallrow:
	lda rdep
	asl
	asl
	asl
	sta t0			;  0 or 8: upper or lower half
	ldy #0
.L34_1:	sec
	lda rh,y
	sbc wrow
	bcc .L34_4
	beq .L34_4
	cmp #8
	bcc .L34_2
	lda #8
.L34_2:	clc
	adc t0
	adc rt,y
	sec
	sbc #1
.L34_3:	sta VDATA
	iny
	cpy #32
	bne .L34_1
	rts
.L34_4:	lda rdep
	clc
	adc #192
	jmp .L34_3
note:	jmp 0xFE77		;  the console's own way to its sound chip

