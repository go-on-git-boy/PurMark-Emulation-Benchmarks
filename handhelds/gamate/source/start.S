; start.S : start of the program, the clock, the loops that draw. Gamate
	.section .zp.bss,"aw",@nobits
	.global tick,ready,pl,st_y,row_from,nf
tick:	.space 2
part_:	.space 2
ready:	.space 1
pl:	.space 1
st_y:	.space 1
nf:	.space 1
row_from: .space 2
p1:	.space 2
p2:	.space 2
oi:	.space 1
r0:	.space 1
sr:	.space 1
n_:	.space 1
h_:	.space 1
h3:	.space 1
w_:	.space 1
col:	.space 1
fi:	.space 30
fb:	.space 30
fx:	.space 30
fy:	.space 30
	.section .bss.b,"aw",@nobits
	.global buf,fi,fb,fx,fy
buf:	.space 160
	.section .head,"ax",@progbits
; where our start file goes: the beginning, and the clock. A real console's own start program looks elsewhere
	jmp _start
	jmp irq
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0x3B
	txs
	lda #0
	tax
1:	sta 0,x
	sta 0x100,x
	sta 0x200,x
	sta 0x300,x
	inx
	bne 1b
	lda #0xE0		; the compiler's own stack; the clock's part has its own above
	sta __rc0
	lda #3
	sta __rc1
	lda #1
	sta 0xC000
	cli
	jmp main
; the clock comes 135.28 times a second: 29066 of 65536 of them are counted, that makes 60
irq:	pha
	clc
	lda part_
	adc #<29066
	sta part_
	lda part_+1
	adc #>29066
	sta part_+1
	bcs 1f
	pla
	rti
1:	txa
	pha
	tya
	pha
	inc tick
	bne 2f
	inc tick+1
2:	lda __rc0
	pha
	lda __rc1
	pha
	lda #0			; an interrupt function leaves 256 bytes free below the stack; there is no room for that here
	sta __rc0
	lda #5
	sta __rc1
	lda #>9f		; the C part is an interrupt function of its own and ends with rti
	pha
	lda #<9f
	pha
	php
	jmp vblank_c
9:	pla
	sta __rc1
	pla
	sta __rc0
	pla
	tay
	pla
	tax
	pla
	rti
	.section .text.loops,"ax",@progbits
	.global copy_row,copy_two,things,out,fill8,mul8a
; void copy_row(u8 x) : 20 bytes from row_from into line x of the strip, which lies upright: eight lines, then the next eight points
copy_row: tax
	ldy #0
	.set c,0
	.rept 20
	lda (row_from),y
	sta buf+c,x
	iny
	.set c,c+8
	.endr
	rts
; the same into two lines
copy_two: tax
	ldy #0
	.set c,0
	.rept 20
	lda (row_from),y
	sta buf+c,x
	sta buf+c+1,x
	iny
	.set c,c+8
	.endr
	rts
; void fill8(u8 col,u8 a,u8 b) : eight lines, a and b in turn. a, x, rc2
fill8:	stx p1
	asl
	asl
	asl
	tax
	lda p1
	sta buf,x
	sta buf+2,x
	sta buf+4,x
	sta buf+6,x
	lda __rc2
	sta buf+1,x
	sta buf+3,x
	sta buf+5,x
	sta buf+7,x
	rts
; void things(void) : what stands in front in these eight lines, the last one of the list first
things:	ldx nf
	bne 1f
	rts
9:	ldx oi
	bne 1f
	rts
1:	dex
	stx oi
	ldy fi,x
	lda im_y,y
	sta h_
	sec
	lda st_y
	adc #31
	sec
	sbc fy,x
	bcc 2f
	cmp h_			; it began above: is anything of it left?
	bcs 9b
	sta sr
	lda #0
	sta r0
	lda h_
	sec
	sbc sr
	cmp #8
	bcc 3f
	lda #8
	jmp 3f
2:	eor #0xff
	clc
	adc #1
	cmp #8
	bcs 9b
	sta r0
	lda #0
	sta sr
	lda #8
	sec
	sbc r0
	cmp h_
	bcc 3f
	lda h_
3:	sta n_
	lda fb,x
	sta 0xC000
	clc
	lda im_l,y
	adc sr
	sta p1
	lda im_h,y
	adc #0
	sta p1+1
	lda h_
	asl
	adc h_
	sta h3
	lda h_
	ldx pl
	beq 4f
	asl
4:	adc p1
	sta p2
	lda p1+1
	adc #0
	sta p2+1
	lda im_w,y
	sta w_
	ldx oi
	lda fx,x
	sta col
5:	lda col
	cmp #20
	bcs 7f
	asl
	asl
	asl
	adc r0
	tax
	ldy #0
6:	lda (p1),y
	and buf,x
	ora (p2),y
	sta buf,x
	inx
	iny
	cpy n_
	bne 6b
7:	inc col
	dec w_
	bne 10f
	jmp 9b
10:	clc
	lda p1
	adc h3
	sta p1
	bcc 8f
	inc p1+1
	clc
8:	lda p2
	adc h3
	sta p2
	bcc 5b
	inc p2+1
	jmp 5b
; void out(void) : the strip into the picture memory, one upright column after the other
out:	lda pl
	beq 1f
	lda #0x80
1:	sta p1
	clc
	lda st_y
	adc #3
	tay
	ldx #0
2:	lda p1
	sta 0x5004
	inc p1
	sty 0x5005
	.set c,0
	.rept 8
	lda buf+c,x
	sta 0x5007
	.set c,c+1
	.endr
	txa
	clc
	adc #8
	tax
	cpx #160
	bne 2b
	rts
; u16 mul8a(u8 a,u8 b) : a product is the difference of two quarter squares. a, x; answer in a, x
mul8a:	stx p1
	sta p2
	sec
	sbc p1
	bcs 1f
	eor #0xff
	clc
	adc #1
1:	tay			; the difference
	clc
	lda p2
	adc p1
	tax
	bcs 2f
	lda squares,x
	sec
	sbc squares,y
	pha
	lda squares+512,x
	sbc squares+512,y
	tax
	pla
	rts
2:	lda squares+256,x
	sec
	sbc squares,y
	pha
	lda squares+768,x
	sbc squares+512,y
	tax
	pla
	rts
