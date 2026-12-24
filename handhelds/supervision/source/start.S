#include "sv_assets.h"
#define SHIFTS SHIFTS0
; start.S : start of the program, the interrupt, the loops that draw. Watara Supervision
BUF = 0x200
V = 136
	.section .zp.bss,"aw",@nobits
	.global tick,shown_,ready,bank_,t_first,t_last,t_rows,t_step,t_shift,t_to,t_from,l_to,sc_
tick:	.space 2
shown_:	.space 2
ready:	.space 1
bank_:	.space 1
t_first: .space 1
t_last:	.space 1
t_rows:	.space 1
t_step:	.space 1
t_shift: .space 1
t_to:	.space 2
t_from:	.space 2
l_to:	.space 2
sc_:	.space 1
carry_:	.space 1
now_:	.space 1
p1:	.space 2
p2:	.space 2
from_:	.space 2
to_:	.space 2
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0xff
	txs
	lda #8
	sta 0x2026
	lda #0
	tax
1:	sta 0,x
	sta 0x100,x
	inx
	bne 1b
	ldy #2
	sty 1
	tay
2:	sta (0),y
	iny
	bne 2b
	inc 1
	ldx 1
	cpx #0x20
	bne 2b
	stx __rc1
	stz __rc0
	lda #9
	sta bank_
	sta 0x2026
	jmp main
; the picture has ended
	.global nmi,irq
irq:	rti
nmi:	pha
	phx
	phy
	inc tick
	bne 1f
	inc tick+1
1:	lda ready
	beq 3f
	sec
	lda tick
	sbc shown_
	cmp every
	bcc 3f
	lda #<BUF		; 136 lines of 40 bytes, 48 bytes apart in the display's memory; the copying is done by the console
	sta from_
	lda #>BUF
	sta from_+1
	lda #<0x4180
	sta to_
	lda #>0x4180
	sta to_+1
	ldy #V
	ldx #0x80
2:	lda from_
	sta 0x2008
	lda from_+1
	sta 0x2009
	lda to_
	sta 0x200a
	lda to_+1
	sta 0x200b
	lda #3
	sta 0x200c
	stx 0x200d
	clc
	lda from_
	adc #40
	sta from_
	bcc 4f
	inc from_+1
	clc
4:	lda to_
	adc #48
	sta to_
	bcc 5f
	inc to_+1
5:	dey
	bne 2b
	lda tick
	sta shown_
	lda tick+1
	sta shown_+1
	stz ready
3:	lda #>9f		; the C part is an interrupt function of its own and ends with rti
	pha
	lda #<9f
	pha
	php
	jmp vblank_c
9:	ply
	plx
	pla
	rti

	.section .text.loops,"ax",@progbits
; void copy_line(u8* to,const u8* from) : 40 bytes. rc2/3, rc4/5
	.global copy_line,copy_two,put_thing,column,mul8a
copy_line:
	ldy #0
	.rept 40
	lda (__rc4),y
	sta (__rc2),y
	iny
	.endr
	rts
	.macro two table,again
	.rept 10
	lda (__rc4),y
	tax
	lda \table,x
	sta (__rc2),y
	sta (p2),y
	iny
	.endr
	cpy #40
	bcs 9f
	jmp \again
9:	rts
	.endm
; void copy_two(u8* to,const u8* from,u8 other) : the same into two lines, through one of two tables. a: other
copy_two:
	pha
	clc
	lda __rc2
	adc #40
	sta p2
	lda __rc3
	adc #0
	sta p2+1
	pla
	bne 2f
	ldy #0
1:	two TABLES0,1b
2:	ldy #0
3:	two TABLES0+256,3b
; void put_thing(void) : t_rows lines of t_step bytes, moved t_shift points to the right, bytes t_first to t_last-1
	.macro thing shift
1:	ldy t_first
	.if \shift
	lda (t_from),y
	tax
	lda SHIFTS+(\shift-1)*512+256,x
	.endif
	iny
2:
	.if \shift
	sta carry_
	lda (t_from),y
	tax
	lda SHIFTS+(\shift-1)*512,x
	ora carry_
	.else
	lda (t_from),y
	.endif
	beq 3f
	sta now_
	tax
	lda (t_to),y
	and SHIFTS+1536,x
	ora now_
	sta (t_to),y
3:	
	.if \shift
	lda (t_from),y
	tax
	lda SHIFTS+(\shift-1)*512+256,x
	.endif
	iny
	cpy t_end
	bne 2b
	clc
	lda t_from
	adc t_step
	sta t_from
	bcc 4f
	inc t_from+1
	clc
4:	lda t_to
	adc #40
	sta t_to
	bcc 5f
	inc t_to+1
5:	dec t_rows
	bne 1b
	rts
	.endm
put_thing:
	ldy t_last
	iny
	sty t_end
	lda t_shift
	beq .L0
	dec
	beq .L1
	dec
	bne .L3
	jmp .L2
.L3:	jmp .L3_
.L0:	thing 0
.L1:	thing 1
.L2:	thing 2
.L3_:	thing 3
; void column(u8 x,u8 y,u8 v) : a: x, x: y, rc2: v
column:	cpx #V
	bcs 9f
	tay
	stx p1
	stz p1+1
	txa
	asl
	rol p1+1
	clc
	adc p1
	bcc 1f
	inc p1+1
	clc
1:	adc #<down
	sta p1
	lda p1+1
	adc #>down
	sta p1+1
	tya
	tax
	lda __rc2
	jmp (p1)
9:	rts
down:
	.set r,0
	.rept V
	sta BUF+r*40,x
	.set r,r+1
	.endr
	rts
; u16 mul8a(u8 a,u8 b) : a product is the difference of two quarter squares. a, x; answer in a, x
mul8a:	stx p1
	sta p2
	sec
	sbc p1
	bcs 1f
	eor #0xff
	inc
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
	.section .zp.bss,"aw",@nobits
t_end:	.space 1
	.section .rodata.tabs,"a",@progbits
	.global row_l,row_h
	.p2align 8
row_l:	.set r,0
	.rept V+1
	.byte <(BUF+r*40)
	.set r,r+1
	.endr
row_h:	.set r,0
	.rept V+1
	.byte >(BUF+r*40)
	.set r,r+1
	.endr
	.section .vec,"a",@progbits
	.short nmi,_start,irq
