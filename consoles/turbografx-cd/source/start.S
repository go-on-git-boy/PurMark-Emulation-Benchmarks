; start.S : start of the program, the interrupts, copying, the film. TurboGrafx-CD. The game lies in the CD unit's memory, from page 0x68 on
#include "disc.h"
#define VDC 0
	.section .zp.bss,"aw",@nobits
	.global tick,shown_,ready,back,l_from,l_to,by_,took,ln
tick:	.space 2
shown_:	.space 2
ready:	.space 1
back:	.space 1
took:	.space 1
ln:	.space 1
lend:	.space 1
px_:	.space 2
pb_:	.space 2
base:	.space 1
m1:	.space 1
m2:	.space 1
	.section .noinit,"aw",@nobits
	.global xl,bb,nxt
l_from:	.space 2
l_to:	.space 2
by_:	.space 2
	.section .lines,"aw",@nobits
	.p2align 8
xl:	.space 512
bb:	.space 512
nxt:	.space 256
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	csh
	cld
	lda #0xff
	tam #1
	lda #0xf8
	tam #2
	ldx #0xff
	txs
	lda #BASE+1
	tam #16
	inc
	tam #32
	inc
	tam #64
	lda #BASE+4
	tam #4
	inc
	tam #8
	stz 0x2000
	.byte 0x73		; tii: clear the memory
	.short 0x2000,0x2001,0x1fff
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	ldx #0
1:	lda __data_load,x
	sta __data_run,x
	inx
	cpx #<__data_size
	bne 1b
	stz 0x0c01
	lda #5
	sta 0x1402
	stz 0x1403
	lda 0x200+VDC+0
	jmp main
	.global mul8a
; u16 mul8a(u8 a,u8 b) : a product is the difference of two quarter squares. a, x; answer in a, x
mul8a:	stx mos8(m1)
	sta mos8(m2)
	sec
	sbc mos8(m1)
	bcs 1f
	eor #0xff
	inc
1:	tay			; the difference
	clc
	lda mos8(m2)
	adc mos8(m1)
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
	.global window
window:	tam #4
	inc
	tam #8
	rts
	.global copy		; from: __rc2/3, how many: a, x
copy:	sta .Lt+5
	stx .Lt+6
	lda __rc2
	sta .Lt+1
	lda __rc3
	sta .Lt+2
	jmp .Lt
	.section .text.film,"ax",@progbits
	.global film_sector	; one sector of the film from the sound chip's memory into the picture memory from film_to on, in 128 parts, so that the lines' interrupts come in time
film_sector:
	ldx #128
1:	sei
	st0 #0
	lda film_to
	sta 0x200+VDC+2
	lda film_to+1
	sta 0x200+VDC+3
	st0 #2
	.set k_,0
	.rept 16
2:	bit 0x180c		; the sound chip needs about 19 steps of the processor for the next byte
	bmi 2b
	lda 0x180a
	sta 0x200+VDC+2+(k_&1)
	nop
	nop
	.set k_,k_+1
	.endr
	cli
	clc
	lda film_to
	adc #8
	sta film_to
	bcc 2f
	inc film_to+1
2:	dex
	beq 3f
	jmp 1b
3:	rts
	.section .data.ramcode,"awx",@progbits
.Lt:	.byte 0xe3		; tia
	.short 0x1111,VDC+2,0x1111
	rts
	.section .start,"ax",@progbits
; the display chip: 0x20 the end of the picture, 0x04 a line
irq1:	pha
	phx
	phy
	lda 0x200+VDC+0
	bit #0x20
	bne frame
	bit #0x04
	beq 9f
	ldy mos8(ln)
	st0 #7
	lda (px_),y
	sta 0x200+VDC+2
	st2 #0
	st0 #8
	tya			; asked for a line early, shown from the next one on, which adds 1
	dec a
	sta 0x200+VDC+2
	lda (pb_),y
	sta 0x200+VDC+3
	lda nxt,y
	sta mos8(ln)
	tay
	cpy mos8(lend)
	bcs 8f
	st0 #6
	tya
	clc
	adc #62
	sta 0x200+VDC+2
	cla
	rol a
	sta 0x200+VDC+3
	bra 7f
8:	st0 #6
	st1 #0
	st2 #0
7:	st0 #2
9:	ply
	plx
	pla
	rti
frame:	inc mos8(tick)
	bne 1f
	inc mos8(tick+1)
1:	lda mos8(ready)
	beq 3f
	sec
	lda mos8(tick)
	sbc mos8(shown_)
	cmp every
	bcc 3f
	lda mos8(back)
	tax
	ora #>xl
	sta mos8(px_+1)
	txa
	ora #>bb
	sta mos8(pb_+1)
	stz mos8(px_)
	stz mos8(pb_)
	lda l_from,x
	sta mos8(lnf)
	lda l_to,x
	sta mos8(lend)
	lda by_,x
	sta mos8(base)
	txa
	eor #1
	sta mos8(back)
	inc mos8(took)
3:	lda mos8(lnf)		; the lines begin again
	sta mos8(ln)
	cmp #250
	beq 4f
	st0 #6
	clc
	adc #62
	sta 0x200+VDC+2
	cla
	rol a
	sta 0x200+VDC+3
	bra 5f
4:	st0 #6
	st1 #0
	st2 #0
5:	st0 #7
	lda (px_)
	sta 0x200+VDC+2
	st2 #0
	st0 #8
	st1 #0
	lda mos8(base)
	ldx mos8(base)
	beq 6f
	lda #1
6:	sta 0x200+VDC+3
	lda #>.Lret		; the C part is an interrupt function of its own and ends with rti
	pha
	lda #<.Lret
	pha
	php
	jmp vblank_c
.Lret:
	ply
	plx
	pla
	rti
irq2:
timer:	sta 0x1403
	rti
	.section .zp.bss,"aw",@nobits
lnf:	.space 1
	.section .vec,"a",@progbits
	.short irq2,irq1,timer,_start,_start
