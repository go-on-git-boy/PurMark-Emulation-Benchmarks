; start.s : start of the program, the interrupts, the loop that counts time to change the picture between two lines, the music, and the loops over all lines
	.include "build/banks.s"
	.include "build/load.s"
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0x40
	stx 0x4017
	ldx #0xff
	txs
	inx
	stx 0x2000
	stx 0x2001
	stx 0x4010
	stx 0xE000
	bit 0x2002
1:	bit 0x2002
	bpl 1b
	lda #0x46		; the program: fixed at 0x8000 and 0xE000, a scene at 0xA000, music at 0xC000
	sta 0x8000
	stx 0x8001
	lda #0x47
	sta 0x8000
	lda #BANK_O
	sta 0x8001
	lda #0x80		; RAM of the cartridge on
	sta 0xA001
	lda #0
	sta 0xA000		; two pages of picture side by side
	tax
2:	sta 0x00,x
	sta 0x100,x
	sta 0x200,x
	sta 0x300,x
	sta 0x400,x
	sta 0x500,x
	sta 0x600,x
	sta 0x700,x
	inx
	bne 2b
	lda #0x60
	sta 0x11
	lda #0
	sta 0x10
	tay
3:	sta (0x10),y
	iny
	bne 3b
	inc 0x11
	bpl 3b
	ldx #<__ram_size
4:	lda __ram_load-1,x
	sta __ram_run-1,x
	dex
	bne 4b
5:	bit 0x2002
	bpl 5b
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	lda #BANK_O
	sta mos8(prg_a)
	lda #0xC0
	sta mos8(sel)
	cli
	jsr main
6:	jmp 6b

	.section .vec,"a",@progbits
	.short nmi,_start,irq

	.section .oam,"aw",@nobits
	.global oam
oam:	.zero 256
	.section .lines,"aw",@nobits
	.global line_x,line_p,line_b,pics,q_hi,q_lo,q_w,q_h,q_t
; for each line of the picture: x, page, bank. Two sets: one is shown while the other is written
line_x:	.zero 512
pics:	.zero 2048		; banks for all lines, sixteen times: two in a page, at 0 and at 88
line_p:	.zero 88
line_b:	.zero 168
; pieces of the picture that change: where, how wide and high, first number
q_hi:	.zero 16
q_lo:	.zero 16
q_w:	.zero 16
q_h:	.zero 16
q_t:	.zero 16

	.section .zp.bss,"aw",@nobits
	.global tick,ready,set_,hk_x,hk_p,hk_b,hk_next,ctrl,ctrl_top,x_top,bank_top,latch,evt,line0,line1,off_,shown,idle,song,bang,q_n,pal_at,pal_v,prg_a,sp_latch,sp_x,sp_b,l_x,l_p,l_b,l_add
tick:	.zero 2
ready:	.zero 1		; the game has a new picture
set_:	.zero 1		; which set of lines is written, 0 or 1
hk_x:	.zero 2		; where the tables of the next picture are, less 144, and in which bank
hk_p:	.zero 2
hk_b:	.zero 2
hk_next: .zero 1
hk_bank: .zero 1
ctrl:	.zero 1		; for 0x2000
ctrl_top: .zero 1	; and what comes with the next picture
x_top:	.zero 2		; how far the upper part is moved: shown, next
bank_top: .zero 6
latch:	.zero 1
evt:	.zero 2
line0:	.zero 1
line1:	.zero 1
off_:	.zero 1		; nothing is shown
shown:	.zero 2		; when the last picture came
idle:	.zero 3
song:	.zero 1
bang:	.zero 1
q_n:	.zero 1
pal_at:	.zero 1
pal_v:	.zero 1
prg_a:	.zero 1		; what is at 0xA000
sel:	.zero 1		; what the main program last wrote to 0x8000
sp_latch: .zero 2	; two places where the page changes its pictures
sp_x:	.zero 2
sp_b:	.zero 8
sp_i:	.zero 1
low_:	.zero 1
idx_:	.zero 1
frac:	.zero 1
spare:	.zero 1
ev_now:	.zero 2
m_ptr:	.zero 2
m_i:	.zero 1
m_left:	.zero 1
q_l:	.zero 1
q_c:	.zero 1
l_x:	.zero 2
l_p:	.zero 2
l_b:	.zero 2
l_add:	.zero 1

	.section .ramcode,"ax",@progbits
; The three tables begin at line 144 and are read from 144 before their start. 113 2/3 cycles for each line; the sample channel takes 4 of every 432 for itself, so 112.62 are left. y is the line; what is written between two lines: bank, x, place in the page
	.global lines
lines:	lda line_p,y		; 5, each table lies so that a page is always crossed
	sta 0x2006		; 4
	sty 0x2005		; 4
	ldx line_x,y		; 5
	txa			; 2
	lsr			; 6
	lsr
	lsr
	ora idy,y		; 4
	sta mos8(low_)		; 3
	lda line_b,y		; 5
	sty mos8(idx_)		; 3
	ldy mos8(low_)		; 3	= 41
	sta 0x8001		; 4
	stx 0x2005		; 4
	sty 0x2006		; 4
	ldy mos8(idx_)		; 3
	iny			; 2	= 58
	ldx #6			; 2
1:	dex			; 6*5-1 = 29
	bne 1b
	lda mos8(frac)		; 3
	clc			; 2
	adc #157		; 2
	sta mos8(frac)		; 3
	bcs 2f			; 2 or 3
2:	cpy mos8(line1)		; 3
	beq 3f			; 2
	jmp lines		; 3	= 112
3:	ldx #0xC7
	stx 0x8000
	lda mos8(prg_a)
	sta 0x8001
	lda mos8(sel)
	sta 0x8000
	pla
	tay
	pla
	tax
	pla
	rti
hook_p = lines+1
hook_x = lines+10
hook_b = lines+22

	.section .text.irq,"ax",@progbits
irq:	pha
	txa
	pha
	tya
	pha
	sta 0xE000
	jmp (ev_now)
; ---- the picture is made of lines from here on
	.global ev_lines,ev_split,ev_none
ev_lines: lda #0xC7		; the tables may be in the window
	sta 0x8000
	lda mos8(hk_bank)
	sta 0x8001
	lda #0xC2
	sta 0x8000
	bit 0x2002
	lda #0
	sta mos8(frac)
	nop
	nop
	nop
	nop
	ldy mos8(line0)
	jmp lines
; ---- pages: other pictures from here on, and moved
ev_split: ldy mos8(sp_i)
	inc mos8(sp_i)
	bit 0x2002
	lda sp_x,y
	sta 0x2005
	sta 0x2005
	tya
	asl
	asl
	tay
	ldx #0
1:	txa
	clc
	adc #0xC2
	sta 0x8000
	lda sp_b,y
	sta 0x8001
	iny
	inx
	cpx #4
	bne 1b
	lda mos8(sp_i)
	cmp #2
	bcs ev_none
	lda mos8(sp_latch+1)
	sta 0xC000
	sta 0xC001
	sta 0xE001
ev_none: lda mos8(sel)
	sta 0x8000
	pla
	tay
	pla
	tax
	pla
	rti

nmi:	pha
	txa
	pha
	tya
	pha
	inc mos8(tick)
	bne 1f
	inc mos8(tick+1)
1:	lda mos8(off_)
	beq 2f
	jmp music
2:	lda mos8(ready)
	bne 3f
	jmp 5f
3:	lda #0
	sta mos8(ready)
	lda mos8(tick)
	sta mos8(shown)
	lda mos8(tick+1)
	sta mos8(shown+1)
	ldx mos8(q_n)
	beq 8f
	lda #0xA4		; from top to bottom
	sta 0x2000
6:	dex
	lda q_lo,x
	sta mos8(q_l)
	lda q_w,x
	sta mos8(q_c)
7:	lda q_hi,x
	sta 0x2006
	lda mos8(q_l)
	sta 0x2006
	inc mos8(q_l)
	lda q_t,x
	inc q_t,x
	ldy q_h,x
9:	sta 0x2007
	dey
	bne 9b
	dec mos8(q_c)
	bne 7b
	cpx #0
	bne 6b
	stx mos8(q_n)
8:	lda mos8(pal_at)
	beq 1f
	ldx #0x3F
	stx 0x2006
	sta 0x2006
	lda mos8(pal_v)
	sta 0x2007
	lda #0
	sta mos8(pal_at)
1:	lda #0
	sta 0x2003
	lda #>oam
	sta 0x4014
	lda mos8(ctrl_top)
	sta mos8(ctrl)
	lda mos8(x_top+1)
	sta mos8(x_top)
	.irp k,0,1
	lda mos8(hk_x+\k)
	sta hook_x+\k
	lda mos8(hk_p+\k)
	sta hook_p+\k
	lda mos8(hk_b+\k)
	sta hook_b+\k
	.endr
	lda mos8(hk_next)
	sta mos8(hk_bank)
5:	lda mos8(ctrl)
	sta 0x2000
	bit 0x2002
	ldx #0
	stx 0x2006
	stx 0x2006
	lda mos8(x_top)
	sta 0x2005
	stx 0x2005
	lda mos8(ctrl)
	sta 0x2000
3:	txa
	ora #0xC0
	sta 0x8000
	lda mos8(bank_top),x
	sta 0x8001
	inx
	cpx #6
	bne 3b
	lda #0
	sta mos8(sp_i)
	lda mos8(latch)
	sta 0xC000
	sta 0xC001
	sta 0xE000
	sta 0xE001
	lda mos8(evt)
	sta mos8(ev_now)
	lda mos8(evt+1)
	sta mos8(ev_now+1)
	lda #0x1E
	sta 0x2001
music:	lda mos8(song)
	bne 1f
	jmp out
1:	ldy #0xC7		; what the sample channel can't do, the noise does
	sty 0x8000
	lda #BANK_N
	sta 0x8001
	ldy #0
	lda (m_ptr),y
	tax
	lda mos8(prg_a)
	sta 0x8001
	inc mos8(m_ptr)
	bne 2f
	inc mos8(m_ptr+1)
2:	txa
	and #15
	sta 0x400E
	txa
	lsr
	lsr
	lsr
	lsr
	ora #0x30
	sta 0x400C
	dec mos8(m_left)
	bne 4f
	ldx mos8(m_i)		; the next piece of the recording: it begins by itself when this one ends
	inx
	stx mos8(m_i)
	cpx #MUS_N
	bcc 3f
	lda #0x0F		; the last one doesn't repeat
	sta 0x4010
	lda #0
	sta mos8(song)
	lda #0x30
	sta 0x400C
	jmp out
3:	lda #0xC6
	sta 0x8000
	lda m_bank,x
	sta 0x8001
	lda m_at,x
	sta 0x4012
	lda m_len,x
	sta 0x4013
	lda m_cnt,x
	sta mos8(m_left)
4:	ldx mos8(bang)
	beq out
	lda #0
	sta mos8(bang)
	lda bang_v,x
	sta 0x4004
	lda bang_s,x
	sta 0x4005
	lda bang_l,x
	sta 0x4006
	lda bang_h,x
	sta 0x4007
out:	lda mos8(sel)
	sta 0x8000
	pla
	tay
	pla
	tax
	pla
	rti
bang_v:	.byte 0,0x92,0x52,0x92,0x12	; short quiet mews and squeaks
bang_s:	.byte 0,0x9B,0x93,0xA3,0x9A
bang_l:	.byte 0,0xC0,0x90,0x60,0x40
bang_h:	.byte 0,0x18,0x19,0x19,0x18

	.section .text.start2,"ax",@progbits
; void music_on(void)
	.global music_on,prg
music_on: lda #0
	sta mos8(m_ptr)
	sta mos8(m_i)
	lda #0xA0
	sta mos8(m_ptr+1)
	lda m_cnt
	sta mos8(m_left)
	lda m_at
	sta 0x4012
	lda m_len
	sta 0x4013
	lda #0x4F
	sta 0x4010
	lda #0x0F
	sta 0x4015
	lda #0x18
	sta 0x400F
	lda #0x1F
	sta 0x4015
	inc mos8(song)
	rts
; void prg(unsigned char bank) : what is at 0xA000. The interrupts put the number at 0x8000 back
prg:	sta mos8(prg_a)
	ldx #0xC7
	stx mos8(sel)
	stx 0x8000
	sta 0x8001
	rts

	.section .text.mul,"ax",@progbits
; unsigned char mulh(unsigned char a, unsigned char b) : the high byte of the product. mulw: both
	.global mulh,mulw
mulw:
mulh:	sta mos8(__rc2)
	stx mos8(__rc3)
	sec
	sbc mos8(__rc3)
	bcs 1f
	eor #0xFF
	adc #1
1:	tay			; the distance
	lda mos8(__rc2)
	clc
	adc mos8(__rc3)
	tax
	bcs 2f
	sec
	lda square_l,x
	sbc square_l,y
	sta mos8(__rc2)
	lda square_h,x
	sbc square_h,y
	tax
	lda mos8(__rc2)
	rts
2:	lda square_l+256,x
	sbc square_l,y
	sta mos8(__rc2)
	lda square_h+256,x
	sbc square_h,y
	tax
	lda mos8(__rc2)
	rts
	.global wait_
; void wait_(void) : until the last picture is taken; counts how long, 22 cycles a turn
wait_:	lda mos8(ready)
	beq 9f
	inc mos8(idle)
	bne 1f
	inc mos8(idle+1)
	bne 2f
	inc mos8(idle+2)
	jmp wait_
1:	nop
	nop
	nop
2:	jmp wait_
9:	rts

	.section .zp.bss,"aw",@nobits
	.global r_h,r_g,r_b
r_h:	.zero 2
r_g:	.zero 2
r_b:	.zero 1
	.section .text.lines,"ax",@progbits
; the land: x grows by the same step from line to line. 25 cycles a line
	.global land_lines,neck_lines,row_lines
	.macro land s
	ldx mos8(r_h+1)
	ldy #0
1:	lda mos8(r_h)
	clc
	adc mos8(r_g)
	sta mos8(r_h)
	txa
	sta line_x+\s*256,y
	adc mos8(r_g+1)
	tax
	iny
	cpy #88
	bne 1b
	rts
	.endm
land_lines: lda mos8(set_)
	beq 3f
	land 1
3:	land 0
; the strings: two waves, 22 cycles a line
	.macro neck s
1:	lda (l_x),y
	clc
	adc (l_p),y
	sta line_x+\s*256,y
	dey
	bpl 1b
	rts
	.endm
neck_lines: ldy #87
	lda mos8(set_)
	beq 3f
	neck 1
3:	neck 0
; void row_lines(unsigned char last, unsigned char n) : one row of the audience
	.macro rowm s
1:	lda (l_x),y
	clc
	adc mos8(l_add)
	sta line_x+\s*256,y
	dey
	dex
	bne 1b
	rts
	.endm
row_lines: tay
	lda mos8(set_)
	beq 3f
	rowm 1
3:	rowm 0

; ---- things in front. void thing(unsigned char shape) : 4 by 2, 3 by 2, 2 by 1, 1 by 1 or 3 by 1 sprites at tx, ty; first number tt, attributes ta. About 27 cycles a sprite when all of it can be seen
	.section .zp.bss,"aw",@nobits
	.global tx,ty,tt,ta,oat,oleft,rp8,l_mx,l_mp,foot_,mid_,shape_
tx:	.zero 2
ty:	.zero 1
tt:	.zero 1
ta:	.zero 1
oat:	.zero 1
oleft:	.zero 1
shape_:	.zero 1
rp8:	.zero 1		; how far along the road we are
foot_:	.zero 1
mid_:	.zero 2		; the middle of the road near us
l_mx:	.zero 2		; x and page of the lines, for the middle of the road
l_mp:	.zero 2
bucket:	.zero 1
ci:	.zero 1
rr:	.zero 1
rs:	.zero 1
rw:	.zero 1
rl:	.zero 1
rhi:	.zero 1
ml:	.zero 1
mh:	.zero 1
p1_:	.zero 2
p2_:	.zero 2
p3_:	.zero 2
p4_:	.zero 2

	.section .text.things,"ax",@progbits
	.global thing,road_things,many_slow,sparks,xx,yy,tattr,tbase,lift,nact
	.macro shape c,r,flip
	ldx mos8(oat)
	lda mos8(ty)
	.set k,0
	.rept \c
	sta oam+k*4,x
	.set k,k+1
	.endr
	.if \r==2
	clc
	adc #16
	.rept \c
	sta oam+k*4,x
	.set k,k+1
	.endr
	.endif
	lda mos8(ta)
	.set k,0
	.rept \c*\r
	sta oam+2+k*4,x
	.set k,k+1
	.endr
	lda mos8(tx)
	.set k,0
	.rept \c
	.if k
	clc
	adc #8
	.endif
	sta oam+3+k*4,x
	.if \r==2
	sta oam+3+(k+\c)*4,x
	.endif
	.set k,k+1
	.endr
	lda mos8(tt)
	clc
	.set j,0
	.rept \r
	.set k,0
	.rept \c
	.if k+j
	adc #2
	.endif
	.if \flip
	sta oam+1+(j*\c+\c-1-k)*4,x
	.else
	sta oam+1+(j*\c+k)*4,x
	.endif
	.set k,k+1
	.endr
	.set j,j+1
	.endr
	txa
	clc
	adc #\c*\r*4
	sta mos8(oat)
	lda mos8(oleft)
	sec
	sbc #\c*\r
	sta mos8(oleft)
	rts
	.endm
thing:	tay
	lda mos8(tx+1)
	bne 5f
	lda mos8(tx)
	cmp lim,y
	bcs 6f
	lda mos8(oat)
	cmp maxo,y
	bcs 6f
	lda mos8(oleft)
	cmp num,y
	bcc 9f
	bit mos8(ta)
	bvc 2f
	tya
	adc #4			; and the carry
	tay
2:	tya
	asl
	tay
	lda go_+1,y
	pha
	lda go_,y
	pha
9:	rts
5:	cmp #0xFF		; left of the picture: is a part of it to be seen?
	bne 9b
	lda mos8(tx)
	cmp #225
	bcc 9b
6:	sty mos8(shape_)
	jmp many_slow
num:	.byte 8,6,2,1,3
lim:	.byte 225,233,241,249,233
maxo:	.byte 225,233,249,253,245
s0:	shape 4,2,0
s1:	shape 3,2,0
s2:	shape 2,1,0
s3:	shape 1,1,0
s4:	shape 3,1,0
s5:	shape 4,2,1
s6:	shape 3,2,1
s7:	shape 2,1,1
s9:	shape 3,1,1
go_:	.short s0-1,s1-1,s2-1,s3-1,s4-1,s5-1,s6-1,s7-1,s3-1,s9-1

; void road_things(void) : everything on the road or on the strings, the nearest first: where it is, how large, and into the list
	.section .fast,"aw",@nobits
head_:	.zero 8
next_:	.zero 48
zz_:	.zero 48
	.section .text.things,"ax",@progbits
; the middle of the road in line y, to ml and mh
middle:	lda #0
	sec
	sbc (l_mx),y
	sta mos8(ml)
	lda (l_mp),y
	and #4
	bne 1f
	rol			; 256 - x
	sta mos8(mh)
	rts
1:	lda #0
	ldx mos8(ml)
	beq 2f			; x is 0

	lda #1			; 512 - x
	cpx #129
	bcc 2f
	lda #0xFF		; -x
2:	sta mos8(mh)
	rts
road_things: ldx #7
	lda #255
1:	sta head_,x
	dex
	bpl 1b
	ldx mos8(nact)
	dex
2:	lda yy,x
	sec
	sbc mos8(rp8)
	and #127
	cmp #5
	bcc 3f
	sta zz_,x
	lsr
	lsr
	lsr
	lsr
	tay
	lda head_,y
	sta next_,x
	txa
	sta head_,y
3:	dex
	bpl 2b
	lda #>square_l
	sta mos8(p1_+1)
	lda #>square_h
	sta mos8(p2_+1)
	lda #>squad_l
	sta mos8(p3_+1)
	lda #>squad_h
	sta mos8(p4_+1)
	lda #0
4:	sta mos8(bucket)
	tay
	ldx head_,y
	bpl 5f
	jmp 8f
5:	stx mos8(ci)
	ldy zz_,x
	lda row_,y
	bne 6f
	jmp 7f
6:	sta mos8(rr)
	lda size_,y
	sta mos8(rs)
	lda wide_,y
	sta mos8(rw)
	lda xx,x
	bpl 1f
	eor #0xFF
	clc
	adc #1
1:	sta mos8(p1_)		; the distance from the middle times the width: 64 is once the width
	sta mos8(p2_)
	eor #0xFF
	sta mos8(p3_)
	sta mos8(p4_)
	ldy mos8(rw)
	sec
	lda (p1_),y
	sbc (p3_),y
	sta mos8(rl)
	lda (p2_),y
	sbc (p4_),y
	ldy #0
	sty mos8(rhi)
	asl mos8(rl)
	rol
	rol mos8(rhi)
	asl mos8(rl)
	rol
	rol mos8(rhi)
	sta mos8(rl)
	ldy mos8(rr)
	jsr middle
	ldx mos8(ci)
	lda xx,x
	bmi 2f
	lda mos8(ml)
	clc
	adc mos8(rl)
	tay
	lda mos8(mh)
	adc mos8(rhi)
	jmp 3f
2:	lda mos8(ml)
	sec
	sbc mos8(rl)
	tay
	lda mos8(mh)
	sbc mos8(rhi)
3:	sta mos8(tx+1)
	tya
	ldy mos8(rs)
	sec
	sbc half,y
	sta mos8(tx)
	bcs 1f
	dec mos8(tx+1)
1:	lda mos8(rr)
	clc
	adc high_,y
	clc
	adc mos8(foot_)
	sta mos8(ty)
	lda lift,x
	beq 1f
	ldx mos8(rw)
	jsr mulh
	stx mos8(rl)
	lda mos8(ty)
	sec
	sbc mos8(rl)
	sta mos8(ty)
	ldx mos8(ci)
	ldy mos8(rs)
1:	lda tattr,x
	sta mos8(ta)
	lda tbase,x
	clc
	adc from_,y
	sta mos8(tt)
	lda sh_,y
	jsr thing
	ldx mos8(ci)
7:	lda next_,x
	bmi 8f
	tax
	jmp 5b
8:	lda mos8(bucket)
	clc
	adc #1
	cmp #8
	beq 9f
	jmp 4b
9:	ldy #80
	jsr middle
	lda mos8(ml)
	sta mos8(mid_)
	lda mos8(mh)
	sta mos8(mid_+1)
	rts
; six sizes: 32 24 16 12 8 5 points
sh_:	.byte 0,1,2,2,3,3
half:	.byte 16,12,8,8,4,4
high_:	.byte 111,111,127,127,127,127	; 144 - 16 for each row of sprites - 1
from_:	.byte 1,17,29,33,37,39
; void sparks(unsigned char sheet, unsigned char attributes)
sparks:	sta mos8(tt)
	stx mos8(ta)
	ldx #SPARKS-1
1:	lda kl,x
	beq 8f
	dec kl,x
	lda kx,x
	clc
	adc kv,x
	sta kx,x
	inc kw,x
	inc kw,x
	lda kw,x
	cmp #0x80
	ror
	cmp #0x80
	ror
	cmp #0x80
	ror
	clc
	adc ky,x
	sta ky,x
	cmp #229
	bcs 7f
	ldy mos8(oleft)
	beq 8f
	dec mos8(oleft)
	ldy mos8(oat)
	sec
	sbc #9
	sta oam,y
	lda mos8(ta)
	sta oam+2,y
	lda kx,x
	sta oam+3,y
	lda kl,x
	lsr
	lsr
	lsr
	stx mos8(ci)
	tax
	lda mos8(tt)
	clc
	adc look_,x
	sta oam+1,y
	ldx mos8(ci)
	tya
	clc
	adc #4
	sta mos8(oat)
8:	dex
	bpl 1b
	rts
7:	lda #0
	sta kl,x
	beq 8b
look_:	.byte 7,5,3,1,1

	.section .tables,"a",@progbits
	.include "notes.s"
