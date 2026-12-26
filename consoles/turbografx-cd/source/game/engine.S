; engine.S : start, interrupts, music, and the reader of the steps' programs (see FORMAT in enc.py). TurboGrafx-16
; memory pages: 0x4000 and 0x6000 the programs, 0x8000 tiles, cells and music, 0xA000 to 0xFFFF the program, its last page is bank 0 of the card
#ifdef SGX /* SuperGrafx: the background on the second picture chip, which st0 to st2 write to as well, the figures on the first */
#define V 0x210
#define W 0x200
#define W1 stz W+2
#define W2 stz W+3
#else
#define V 0x200
#define W 0x200
#define W1 st1 #0
#define W2 st2 #0
#endif
#define Z(x) mos8(x)
#ifdef CD
#include "disc.h"
#endif
	.section .zp.bss,"aw",@nobits
	.global tick,ready,pp,pb,h0,h1,nslot,nmask,linemode,mu_bank,mu_part,mu_p,mu_left,cr,curpart,px,py,nx,ny,bxa
tick:	.space 2
ready:	.space 1
linemode: .space 1
pp:	.space 2		; the program
pb:	.space 1
q_:	.space 2
r_:	.space 2
ln:	.space 1
px:	.space 2		; the lines that are shown: sideways, down
py:	.space 2
nx:	.space 1		; the page of the next ones
ny:	.space 1
al:	.space 1
ah:	.space 1
sl:	.space 1
sh:	.space 1
add2:	.space 1
cnt:	.space 1
msk:	.space 1
slot:	.space 1
zx:	.space 2
zy:	.space 2
h0:	.space 1
h1:	.space 1
nslot:	.space 1
nmask:	.space 1
used:	.space 1
flags:	.space 1
curpart: .space 1
mu_part: .space 1
mu_bank: .space 1
mu_p:	.space 2
mu_left: .space 2
mu_vol:	.space 1
mu_x:	.space 1
savm:	.space 1
	.section .lines,"aw",@nobits
	.p2align 8
bxa:	.space 128
bya:	.space 128
bxb:	.space 128
byb:	.space 128
	.section .noinit,"aw",@nobits
	.global dn
dn:	.space 48		; cells of a thing, 0: not there
dlo:	.space 48
dhi:	.space 48
dbk:	.space 48
xl:	.space 48
xh:	.space 48
yl:	.space 48
yh:	.space 48
mubuf:	.space 33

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
#ifdef CD
	lda #BASE+1
	tam #32
	inc
	tam #64
	lda #0x40		; the Arcade Card's first way in: every read gives the next byte
	tam #16
#else
	lda #1
	tam #32
	inc
	tam #64
#endif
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
#ifdef SGX
	lda #0x33		; both chips on, the first in front
	sta 0x208
	sta 0x209
	stz 0x20a
	stz 0x20b
	stz 0x20c
	stz 0x20d
	lda #1
	sta 0x20e
#endif
#ifdef CD
	lda #5			; only the picture chip
	sta 0x1402
	stz 0x1403
	jmp main
#endif
	lda #1			; only the timer and the picture chip
	sta 0x1402
	stz 0x1403
	jmp main

	.section .vec,"a",@progbits
	.short irq2,irq1,timer,_start,_start

	.section .text.irq,"ax",@progbits
irq2:	rti
; ---- the picture chip: a line, or the end of the picture
irq1:	pha
	lda V
	bit #0x20
	bne frame
	bit #0x04
	beq 9f
	phy
	ldy Z(ln)
	st0 #7
	lda (px),y
	sta V+2
	st2 #0
	st0 #8
	lda (py),y
	sta V+2
	st2 #0
	iny
	sty Z(ln)
	cpy #120
	bcs 8f
	st0 #6
	tya
	asl a
	clc
	adc #63
	sta V+2
	cla
	rol a
	sta V+3
	st0 #2
	ply
9:	pla
	rti
8:	st0 #6
	st1 #0
	st2 #0
	st0 #2
	ply
	pla
	rti
frame:	inc Z(tick)
	bne 1f
	inc Z(tick+1)
1:	lda Z(ready)
	beq 2f
	stz Z(ready)
	lda Z(nx)
	sta Z(px+1)
	lda Z(ny)
	sta Z(py+1)
2:	lda Z(linemode)
	beq 3f
	st0 #7
	lda (px)
	sta V+2
	st2 #0
	st0 #8
	lda (py)
	inc a
	sta V+2
	st2 #0
	lda #1
	sta Z(ln)
	st0 #6
	st1 #65
	st2 #0
	st0 #2
	pla
	rti
3:	st0 #6
	st1 #0
	st2 #0
	st0 #7
	st1 #0
	st2 #0
	st0 #8
	st1 #0
	st2 #0
	st0 #2
	pla
	rti

; ---- music: a block of 32 samples plays on two voices, the next one is written into the two others meanwhile
timer:	sta 0x1403
#ifdef CD
	rti
#else
	pha
	phx
	phy
	ldx Z(mu_x)		; the voices that play now go off, the full ones on; one after the other, so that they never sound together
	lda Z(mu_vol)
	ora #0x80
	ldy paira,x
	sty 0x800
	stz 0x804
	ldy pairb,x
	sty 0x800
	sta 0x804
	iny
	pha
	lda paira,x
	inc a
	sta 0x800
	stz 0x804
	pla
	sty 0x800
	sta 0x804
	txa
	eor #1
	sta Z(mu_x)
	cli
	lda Z(mu_left)
	ora Z(mu_left+1)
	bne 1f
	stz Z(mu_vol)		; nothing left: silence
	jmp 9f
1:	lda Z(mu_left)
	bne 2f
	dec Z(mu_left+1)
2:	dec Z(mu_left)
	tma #16
	pha
	lda Z(mu_bank)
	tam #16
	ldy Z(mu_part)
	sta 0xfff0,y
	cly
	.set i,0
	.rept 11
	lda (mu_p),y
	sta mubuf+i
	tax
	iny
	lda t1,x
	sta mubuf+i+2
	lda (mu_p),y
	sta mubuf+i+1
	tax
	lda t2,x
	iny
	ora mubuf+i+2
	sta mubuf+i+2
	.set i,i+3
	.endr
	pla
	tam #16
	ldy Z(curpart)
	sta 0xfff0,y
	clc			; the next block, 372 in a page
	lda Z(mu_p)
	adc #22
	sta Z(mu_p)
	bcc 3f
	inc Z(mu_p+1)
3:	lda Z(mu_p+1)
	cmp #0x9f
	bcc 5f
	lda Z(mu_p)
	cmp #0xf8
	bcc 5f
	stz Z(mu_p)
	lda #0x80
	sta Z(mu_p+1)
	lda Z(mu_bank)
	inc a
	bpl 4f
	inc Z(mu_part)
	lda #0x40
4:	sta Z(mu_bank)
5:	lda mubuf+32
	sta Z(mu_vol)
	ldx Z(mu_x)		; the pair that was switched off
	ldy pairb,x
	sty 0x800
	lda #0x40
	sta 0x804
	lda Z(mu_vol)
	sta 0x804
	.byte 0xd3		; tin
	.short mubuf,0x806,32
	iny
	sty 0x800
	lda #0x40
	sta 0x804
	lda Z(mu_vol)
	sta 0x804
	.byte 0xd3
	.short mubuf,0x806,32
9:	ply
	plx
	pla
	rti
#endif
	.section .rodata.t,"a",@progbits
pairb:	.byte 0,2		; x: which pair is full
paira:	.byte 2,0
	.p2align 8
t1:	.set i,0
	.rept 256
	.byte i/32
	.set i,i+1
	.endr
t2:	.set i,0
	.rept 256
	.byte (i/32)*8&31
	.set i,i+1
	.endr
dl:	.set i,0		; a difference between two places, for one of the eight pairs of lines between them
	.rept 256
	.byte (i*32)&255
	.set i,i+1
	.endr
dh:	.set i,0
	.rept 256
	.if i<128
	.byte i/8
	.else
	.byte ((i-256)*32>>8)&255
	.endif
	.set i,i+1
	.endr

; ---- the reader
	.macro SELW		; the figures' memory: a place comes
#ifdef SGX
	stz W
#else
	sei
	st0 #0
#endif
	.endm
	.macro DATW		; then what goes there
#ifdef SGX
	lda #2
	sta W
#else
	st0 #2
	cli
#endif
	.endm
	.section .data.ramcode,"awx",@progbits
tia_:	.byte 0xe3		; tia: from, to the picture chip, how many
tf:	.short 0,V+2
tn:	.short 32
	rts
	.section .text.run,"ax",@progbits
; a far place of three bytes at (pp),y goes to r_ and its bank is put in
farp:	lda (pp),y
	pha
	iny
	lda (pp),y
	sta Z(r_)
	iny
	lda (pp),y
	sta Z(r_+1)
	pla
	tam #4
	inc a
	tam #8
	rts
home:	lda Z(pb)		; back to the program
	tam #4
	inc a
	tam #8
	rts
; pp moves on by a
skip:	clc
	adc Z(pp)
	sta Z(pp)
	bcc 1f
	inc Z(pp+1)
1:	rts

	.global run_
run_:	jsr home
	lda (pp)
	sta Z(flags)
	lda #1
	jsr skip
	lda Z(flags)
	bit #1
	beq 1f
	cly
	jsr farp
	lda Z(r_+1)		; bit 7: it is in the card's second part, bits 5 and 6 say in which half megabyte
	bpl 2f
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	and #3
	sta Z(curpart)
	tax
	sta 0xfff0,x
2:	lda Z(r_+1)
	and #0x1f
	ora #0x40
	sta Z(r_+1)
	jsr maps
	jsr home
	lda #3
	jsr skip
1:	lda Z(flags)
	bit #2
	beq 1f
	stz Z(add2)
	lda #<bxa
	sta Z(q_)
	lda Z(px)
	eor #0			; the page that isn't shown
	lda #>bxa
	cmp Z(px+1)
	bne 2f
	lda #>bxb
2:	sta Z(q_+1)
	sta Z(nx)
	jsr curve
1:	lda Z(flags)
	bit #4
	beq 1f
	lda #2
	sta Z(add2)
	lda #<bya
	sta Z(q_)
	lda #>bya
	cmp Z(py+1)
	bne 2f
	lda #>byb
2:	sta Z(q_+1)
	sta Z(ny)
	jsr curve
1:	lda Z(flags)
	bit #8
	beq 1f
	cly
	jsr farp
	jsr tiles
	jsr home
	lda #3
	jsr skip
1:	lda Z(flags)
	bit #16
	beq 1f
	jsr cells
1:	lda Z(flags)
	bit #32
	beq 1f
	jsr things
	jsr sprites
1:	jsr home
	lda Z(pp+1)		; the next program begins in the first of the two pages
	cmp #0x60
	bcc 1f
	sbc #0x20
	sta Z(pp+1)
	inc Z(pb)
1:	rts

; the map: rows of entries
maps:	lda (r_)
	beq 9f
	tax
	asl a
	sta tn
	stz tn+1
	ldy #1
	sei
	st0 #0
	lda (r_),y
	sta V+2
	iny
	lda (r_),y
	sta V+3
	st0 #2
	cli
	clc
	lda Z(r_)
	adc #3
	sta tf
	lda Z(r_+1)
	adc #0
	sta tf+1
	jsr tia_
	clc
	lda tf
	adc tn
	sta Z(r_)
	lda tf+1
	adc #0
	sta Z(r_+1)
	bra maps
9:	rts

; sixteen places become 120, one for two lines
curve:	cly
	lda (pp)
	sta Z(ah)
	stz Z(al)
	lda Z(add2)
	beq 1f
	lda Z(ah)		; lines: 64 is where they are, and the line before is asked for
	sec
	sbc #65
	sta Z(ah)
1:	lda #0x80
	sta Z(al)
	stz Z(cnt)
2:	ldy Z(cnt)
	iny
	sec
	lda (pp),y
	dey
	sbc (pp),y
	tax
	lda dl,x
	sta Z(sl)
	lda dh,x
	clc
	adc Z(add2)
	sta Z(sh)
	tya
	asl a
	asl a
	asl a
	tay
	clc
	.rept 8
	lda Z(ah)
	sta (q_),y
	iny
	lda Z(al)
	adc Z(sl)
	sta Z(al)
	lda Z(ah)
	adc Z(sh)
	sta Z(ah)
	clc
	.endr
	inc Z(cnt)
	lda Z(cnt)
	cmp #15
	beq 3f
	jmp 2b
3:	lda #16
	jmp skip

; tiles: number in the card's second part, 32 bytes each, and where they go
tiles:	lda #32
	sta tn
	stz tn+1
#ifdef CD
	stz tf
	lda #0x80
	sta tf+1
#endif
1:	lda (r_)
	bne 2f
	rts
2:	sta Z(cnt)
	cly
	iny
3:	lda (r_),y		; low byte of the number: the place in the page
#ifdef CD
	iny
	tax
	asl a
	asl a
	asl a
	asl a
	asl a
	sta 0x1a02
	lda (r_),y
	iny
	sta Z(ah)		; the number's 16 bits, three to the right
	txa
	lsr Z(ah)
	ror a
	lsr Z(ah)
	ror a
	lsr Z(ah)
	ror a
	sta 0x1a03
	lda Z(ah)
	sta 0x1a04
#else
	iny
	tax
	asl a
	asl a
	asl a
	asl a
	asl a
	sta tf
	txa
	lsr a
	lsr a
	lsr a
	ora #0x80
	sta tf+1
	lda (r_),y
	iny
	tax
	and #0x3f
	ora #0x40
	tam #16
	txa
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	cmp Z(curpart)
	beq 4f
	sta Z(curpart)
	tax
	sta 0xfff0,x
#endif
4:	sei
	st0 #0
	lda (r_),y
	sta V+2
	iny
	lda (r_),y
	sta V+3
	iny
	st0 #2
	cli
	jsr tia_
	cpy #240		; the pointer moves on now and then
	bcc 5f
	tya
	clc
	adc Z(r_)
	sta Z(r_)
	bcc 6f
	inc Z(r_+1)
6:	cly
5:	dec Z(cnt)
	bne 3b
	tya
	clc
	adc Z(r_)
	sta Z(r_)
	bcc 1b
	inc Z(r_+1)
	bra 1b

; cells of 16 by 16 points, packed: for eight bytes a byte that says which are not empty
cells:	lda (pp)
	sta Z(cnt)
	lda #1
	jsr skip
#ifdef CD
1:	cly
	lda (pp),y
	sta 0x1a02
	iny
	lda (pp),y
	sta 0x1a03
	iny
	lda (pp),y
	sta 0x1a04
	iny
#else
1:	cly
	lda (pp),y
	tax
	and #0x3f
	ora #0x40
	tam #16
	txa
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	lsr a
	cmp Z(curpart)
	beq 2f
	sta Z(curpart)
	tax
	sta 0xfff0,x
2:	iny
	lda (pp),y
	sta Z(r_)
	iny
	lda (pp),y
	sta Z(r_+1)
	iny
#endif
	SELW
	lda (pp),y
	sta W+2
	iny
	lda (pp),y
	sta W+3
	DATW
	cly
	ldx #16
#ifdef CD
3:	lda 0x8000
	sta Z(msk)
	.rept 4
	asl Z(msk)
	bcs 4f
	W1
	bra 5f
4:	lda 0x8000
	sta W+2
5:	asl Z(msk)
	bcs 4f
	W2
	bra 5f
4:	lda 0x8000
	sta W+3
5:
	.endr
#else
3:	lda (r_),y
	iny
	sta Z(msk)
	.rept 4
	asl Z(msk)
	bcs 4f
	W1
	bra 5f
4:	lda (r_),y
	iny
	sta W+2
5:	asl Z(msk)
	bcs 4f
	W2
	bra 5f
4:	lda (r_),y
	iny
	sta W+3
5:
	.endr
#endif
	dex
	beq 6f
	jmp 3b
6:	lda #5
	jsr skip
	dec Z(cnt)
	beq 7f
	jmp 1b
7:	rts

; what happens to the things: new pictures and places, then small moves
things:	cly
	lda (pp),y
	cmp #0xff
	beq moves
	iny
	tax
	bmi 1f
	jsr place		; only a place
	lda #5
	jsr skip
	bra things
1:	and #0x7f
	tax
	jsr place
	lda (pp),y
	sta dn,x
	iny
	pha
	tya
	jsr skip
	lda Z(pp)
	sta dlo,x
	lda Z(pp+1)
	sta dhi,x
	lda Z(pb)
	sta dbk,x
	pla
	sta Z(cnt)		; six bytes a cell
	asl a
	clc
	adc Z(cnt)
	asl a
	jsr skip
	bra things
place:	lda (pp),y
	sta xl,x
	iny
	lda (pp),y
	sta xh,x
	iny
	lda (pp),y
	sta yl,x
	iny
	lda (pp),y
	sta yh,x
	iny
	rts
moves:	lda #1
	jsr skip
	lda Z(pp)		; r_: the bits, y: the small moves behind them
	sta Z(r_)
	lda Z(pp+1)
	sta Z(r_+1)
	ldy Z(nmask)
	clx
	stz Z(slot)
1:	lda (r_)
	bne 2f
	txa
	clc
	adc #8
	tax
	bra 6f
2:	sta Z(msk)
	lda #8
	sta Z(cnt)
3:	lsr Z(msk)
	bcc 5f
	lda (pp),y
	iny
	pha
	and #0x0f		; down
	bit #8
	beq 4f
	ora #0xf0
	clc
	adc yl,x
	sta yl,x
	bcs 7f
	dec yh,x
	bra 7f
4:	clc
	adc yl,x
	sta yl,x
	bcc 7f
	inc yh,x
7:	pla			; sideways
	lsr a
	lsr a
	lsr a
	lsr a
	bit #8
	beq 4f
	ora #0xf0
	clc
	adc xl,x
	sta xl,x
	bcs 5f
	dec xh,x
	bra 5f
4:	clc
	adc xl,x
	sta xl,x
	bcc 5f
	inc xh,x
5:	inx
	dec Z(cnt)
	bne 3b
6:	inc Z(r_)
	bne 8f
	inc Z(r_+1)
8:	inc Z(slot)
	lda Z(slot)
	cmp Z(nmask)
	bne 1b
	tya
	jmp skip

; all things that are there go to the picture chip's list. h0 and h1 add up where everything is
sprites:
	SELW
	W1
	lda #0x7f
	sta W+3
	DATW
	lda #64
	sta Z(used)
	clx
1:	lda dn,x
	bne 7f
	jmp 8f
7:
	sta Z(cnt)
	lda dlo,x
	sta Z(r_)
	lda dhi,x
	sta Z(r_+1)
	lda dbk,x
	tam #4
	inc a
	tam #8
	lda xl,x
	sta Z(zx)
	lda xh,x
	sta Z(zx+1)
	lda yl,x
	sta Z(zy)
	lda yh,x
	sta Z(zy+1)
	ldy #1
2:	lda (r_),y		; down
	dey
	clc
	adc Z(zy)
	sta W+2
	sta Z(al)
	cla
	adc Z(zy+1)
	and #3
	sta W+3
	lda (r_),y
	iny
	iny
	clc
	adc Z(zx)
	sta W+2
	sta Z(ah)
	cla
	adc Z(zx+1)
	and #3
	sta W+3
	lda Z(al)
	adc Z(h0)
	sta Z(h0)
	adc Z(h1)
	sta Z(h1)
	lda Z(ah)
	adc Z(h0)
	sta Z(h0)
	adc Z(h1)
	sta Z(h1)
	lda (r_),y
	iny
	sta W+2
	lda (r_),y
	iny
	sta W+3
	lda (r_),y
	iny
	sta W+2
	lda (r_),y
	iny
	iny
	sta W+3
	dec Z(used)
	beq 9f
	dec Z(cnt)
	beq 8f
	jmp 2b
8:	inx
	cpx Z(nslot)
	beq 3f
	jmp 1b
3:	W1			; the rest of the list is empty
	W2
	W1
	W2
	W1
	W2
	W1
	W2
	dec Z(used)
	bne 3b
9:	rts

#ifdef CD
	.section .text.cd,"ax",@progbits
	.global sector,ram8,sum_
; one sector from the drive to the Arcade Card's next places. sum_ and sum_+1 add up what came
sector:	lda 0x1800
	and #0xf8
	cmp #0xc8
	bne sector
	ldx #8
	cly
1:	lda 0x1808
	sta 0x1a00
	clc
	adc Z(sum_)
	sta Z(sum_)
	adc Z(sum_+1)
	sta Z(sum_+1)
	iny
	bne 1b
	dex
	bne 1b
	rts
; 8 KB from the Arcade Card to the bank in a
ram8:	tay
	tma #4
	pha
	tya
	tam #4
	.byte 0x73		; tii
	.short 0x8000,0x4000,0x2000
	pla
	tam #4
	rts
	.section .zp.bss,"aw",@nobits
sum_:	.space 2
#endif
