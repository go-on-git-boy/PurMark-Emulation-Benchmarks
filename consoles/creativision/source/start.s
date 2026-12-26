;  CreatiVision: header, start and the fast drawing. No interrupts: the picture counter reads the video chip's status register.
	.globl tick,va,vn,vp,b8,dx,dy,rx,ry,rdep,rtyp,cl,cr,cm,cg,ck8,wrow
	.globl poll,vaddr,vcopy,vfill,ray,vput,note,rh,rt,start,rb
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
	.byte 2,0xC3,6,0xFF,3,0x36,7,1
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
regs:	.byte 0x87,1,0x86,7,0x85,0x36,0x84,3,0x83,0xFF,0x82,6,0x81,0xC3,0x80,2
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
note:	jmp 0xFE77		;  the console's own way to its sound chip

