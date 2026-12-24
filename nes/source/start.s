; start.s : start of the program, the interrupts, and the loop that counts time to change the picture between two lines
	.ifndef WAIT
	WAIT = 4
	.endif
	.section .drums,"a",@progbits
	.incbin "drums.bin"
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
	lda #6			; the program is 32 KB in one piece
	sta 0x8000
	lda #0
	sta 0x8001
	lda #7
	sta 0x8000
	lda #1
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
	cli
	jsr main
6:	jmp 6b

	.section .vec,"a",@progbits
	.short nmi,_start,irq

	.section .oam,"aw",@nobits
	.global oam
oam:	.zero 256
	.section .lines,"aw",@nobits
	.global line_x,line_p,line_b
; for each line of the picture: x, page, bank. Two sets: one is shown while the other is written
line_x:	.zero 512
line_p:	.zero 512
line_b:	.zero 512

	.section .zp.bss,"aw",@nobits
	.global tick,ready,set_,ctrl,ctrl_top,x_top,bank_top,mode,latch,latch2,evt,line0,line1,x_mid,p_mid,bank_mid,off_,hold,every,shown,bar_at,bar_hi,bar_t,send_n,send_from,send_col,idle,song,bang,wave
tick:	.zero 2
ready:	.zero 1		; the game has a new picture
set_:	.zero 1		; which set of lines is shown, 0 or 1
ctrl:	.zero 1		; for 0x2000
ctrl_top: .zero 1	; and what comes with the next picture
x_top:	.zero 2		; how far the upper part is moved: shown, next
bank_top: .zero 6
mode:	.zero 1		; 0x80: four 1 KB pieces for the background, 0: two of 2 KB
latch:	.zero 1
latch2:	.zero 1
evt:	.zero 2
line0:	.zero 1
line1:	.zero 1
x_mid:	.zero 2
p_mid:	.zero 1
bank_mid: .zero 3
off_:	.zero 1		; nothing is shown
hold:	.zero 1		; ticks until the next picture may come
every:	.zero 1
shown:	.zero 2		; when the last one came
bar_at:	.zero 1
bar_hi:	.zero 1
bar_t:	.zero 1
send_n:	.zero 1		; columns of the maze still to send
send_from: .zero 1	; which of the two buffers
send_col: .zero 1
idle:	.zero 3
song:	.zero 1
bang:	.zero 1
wave:	.zero 1
low_:	.zero 1
idx_:	.zero 1
frac:	.zero 1
count:	.zero 1
place:	.zero 1
fx:	.zero 1
ptr:	.zero 2
ev_now:	.zero 2

	.section .ramcode,"ax",@progbits
; 113 2/3 cycles for each line. y is the line; what is written between two lines: bank, x, place in the page
	.global lines
lines:	lda line_p,y		; 4
	sta 0x2006		; 4
	sty 0x2005		; 4
	ldx line_x,y		; 4
	txa			; 2
	lsr			; 6
	lsr
	lsr
	ora idy,y		; 4
	sta mos8(low_)		; 3
	lda line_b,y		; 4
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
	nop			; 2
	nop			; 2	= 93
	lda mos8(frac)		; 3
	clc			; 2
	adc #171		; 2
	sta mos8(frac)		; 3
	bcs 2f			; 2 or 3
2:	cpy mos8(line1)		; 3
	beq 3f			; 2
	jmp lines		; 3	= 113
3:	pla
	tay
	pla
	tax
	pla
	rti
	.global hook_p,hook_x,hook_b
hook_p = lines+2
hook_x = lines+11
hook_b = lines+23

	.section .text.irq,"ax",@progbits
irq:	pha
	txa
	pha
	tya
	pha
	sta 0xE000
	jmp (ev_now)
; ---- the picture is made of lines from here on
	.global ev_lines,ev_half,ev_status,ev_crowd
ev_lines: lda mos8(mode)
	ora #2
	sta 0x8000
	bit 0x2002
	lda #0
	sta mos8(frac)
	ldx #WAIT
1:	dex
	bne 1b
	ldy mos8(line0)
	jmp lines
; ---- the lower half of the maze has its own pictures
ev_half: lda mos8(latch2)		; the chip takes it at the end of this line
	sta 0xC000
	lda #0
	sta 0x8000
	ldx #WAIT+9
1:	dex
	bne 1b
	lda mos8(bank_mid)
	ldx mos8(bank_mid+1)
	ldy #1
	sta 0x8001
	sty 0x8000
	stx 0x8001
	lda #<ev_status
	ldy #>ev_status
	bne again
ev_status: lda mos8(mode)
	and #0x80
	beq 1f
	ora #2
1:	sta 0x8000
	lda mos8(bank_mid+2)
	sta 0x8001
	jmp done
; ---- the strip of sky ends, the floors begin
ev_crowd: lda mos8(latch2)
	sta 0xC000
	bit 0x2002
	ldx #WAIT+6
1:	dex
	bne 1b
	lda mos8(p_mid)
	sta 0x2006
	lda #48
	sta 0x2005
	lda mos8(x_mid)
	tax
	lsr
	lsr
	lsr
	ora #(48&0xF8)<<2&0xFF
	stx 0x2005
	sta 0x2006
	ldx #0
	ldy mos8(bank_mid)
2:	txa
	ora #0x82
	sta 0x8000
	sty 0x8001
	iny
	inx
	cpx #2
	bne 2b
	lda #<ev_lines
	ldy #>ev_lines
again:	sta mos8(ev_now)
	sty mos8(ev_now+1)
	sta 0xE001
done:	pla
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
2:	lda mos8(send_n)	; the maze: up to 9 columns each time, the lower half is the upper one upside down
	beq 6f
	jsr send
6:	lda mos8(hold)
	beq 7f
	dec mos8(hold)
	bne 5f
7:	lda mos8(ready)
	beq 5f
	lda mos8(send_n)
	bne 5f
	sta mos8(ready)
	lda mos8(every)
	sta mos8(hold)
	lda mos8(tick)
	sta mos8(shown)
	lda mos8(tick+1)
	sta mos8(shown+1)
	lda #0
	sta 0x2003
	lda #>oam
	sta 0x4014
	lda mos8(ctrl_top)
	sta mos8(ctrl)
	lda mos8(x_top+1)
	sta mos8(x_top)
	lda mos8(set_)
	eor #1
	sta mos8(set_)
	clc
	adc #>line_x
	sta hook_x
	adc #2
	sta hook_p
	adc #2
	sta hook_b
	lda mos8(bar_at)
	beq 5f
	ldx mos8(bar_t)
	ldy mos8(bar_hi)
	sty 0x2006
	sta 0x2006
	stx 0x2007
	iny
	iny
	iny
	iny
	sty 0x2006
	sta 0x2006
	stx 0x2007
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
	ora mos8(mode)
	sta 0x8000
	lda mos8(bank_top),x
	sta 0x8001
	inx
	cpx #6
	bne 3b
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
1:	lda mos8(bang)
	beq 2f
	ldx #0
	stx mos8(bang)
	tax
	lda bang_v,x
	sta 0x400C
	lda bang_p,x
	sta 0x400E
	lda #0x18
	sta 0x400F
2:	dec mos8(count)
	bmi 1f
	jmp out
1:	lda #7
	sta mos8(count)
	ldx mos8(place)
	lda #0x86
	sta 0x4000
	lda #0x08
	sta 0x4001
	sta 0x4005
	lda tune_l,x
	sta 0x4002
	lda tune_h,x
	ora #0x18
	sta 0x4003
	txa
	and #1
	bne 3f
	lda #0x44
	sta 0x4004
	lda second_l,x
	sta 0x4006
	lda second_h,x
	ora #0x18
	sta 0x4007
3:	txa
	and #3
	bne 4f
	txa
	lsr
	lsr
	tay
	lda #0x60
	sta 0x4008
	lda bass_l,y
	sta 0x400A
	lda bass_h,y
	ora #0x18
	sta 0x400B
4:	lda mos8(song)		; drums from the cartridge: they take time from the processor, so not where lines are counted
	cmp #2
	bne 7f
	txa
	and #3
	bne 7f
	lda #0x0F
	sta 0x4015
	lda #0x08
	sta 0x4010
	txa
	and #4
	beq 5f
	ldy #4			; 256 bytes further
	lda #16
	bne 6f
5:	ldy #0
	lda #15
6:	pha
	tya
	clc
	adc #0xF0		; 0xC000 + 0xF0 * 64 = 0xFC00
	sta 0x4012
	pla
	sta 0x4013
	lda #0x1F
	sta 0x4015
7:	inx
	txa
	and #31
	sta mos8(place)
out:	pla
	tay
	pla
	tax
	pla
	rti
bang_v:	.byte 0,0x06,0x04,0x03,0x08
bang_p:	.byte 0,0x0C,0x0A,0x05,0x0D

; ---- columns of the maze go to the page that is not shown
	.global walls
	.section .lines,"aw",@nobits
walls:	.zero 512
	.section .text.irq,"ax",@progbits
send:	lda #0xA4		; from top to bottom
	sta 0x2000
	lda mos8(send_n)
	ldx #0
	sec
	sbc #8
	bcc 1f
	sta mos8(send_n)
	lda #8
	bne 2f
1:	adc #8
	stx mos8(send_n)
2:	sta mos8(count_c)
3:	ldy #0x20		; row 4
	lda mos8(ctrl)
	and #1
	bne 4f
	ldy #0x24
4:	sty 0x2006
	lda mos8(send_col)
	clc
	adc #0x82
	sta 0x2006
	lda mos8(send_col)
	asl
	asl
	asl
	tax
	lda mos8(send_from)
	beq 5f
	jmp 6f
	.macro column page
	.irp k,0,1,2,3,4,5,6,7,7,6,5,4,3,2,1,0
	lda walls+\page*256+\k,x
	sta 0x2007
	.endr
	.endm
5:	column 0
	jmp 7f
6:	column 1
7:	inc mos8(send_col)
	dec mos8(count_c)
	beq 8f
	jmp 3b
8:	rts
	.section .zp.bss,"aw",@nobits
count_c: .zero 1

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
	.global r_h,r_g,r_o,r_s,r_b,r_p
r_h:	.zero 2
r_g:	.zero 2
r_o:	.zero 3
r_s:	.zero 1
r_b:	.zero 2
r_p:	.zero 1
	.section .bss.deep,"aw",@nobits
	.global deep
deep:	.zero 88
	.section .zp.bss,"aw",@nobits
	.global c_sx,c_sz,c_dx,c_dz,c_ix,c_iz,c_cell
c_sx:	.zero 2
c_sz:	.zero 2
c_dx:	.zero 2
c_dz:	.zero 2
c_ix:	.zero 1
c_iz:	.zero 1
c_cell:	.zero 1
	.section .text.ray,"ax",@progbits
; unsigned char ray(void) : from square to square of the maze until there is a wall; 0 or 1: which side of it. About 55 cycles a square
	.global ray
ray:	ldx mos8(c_cell)
1:	lda mos8(c_sx)
	cmp mos8(c_sz)
	lda mos8(c_sx+1)
	sbc mos8(c_sz+1)
	bcs 2f
	txa
	adc mos8(c_ix)
	tax
	lda maze,x
	bne 8f
	clc
	lda mos8(c_sx)
	adc mos8(c_dx)
	sta mos8(c_sx)
	lda mos8(c_sx+1)
	adc mos8(c_dx+1)
	sta mos8(c_sx+1)
	jmp 1b
2:	clc
	txa
	adc mos8(c_iz)
	tax
	lda maze,x
	bne 9f
	clc
	lda mos8(c_sz)
	adc mos8(c_dz)
	sta mos8(c_sz)
	lda mos8(c_sz+1)
	adc mos8(c_dz+1)
	sta mos8(c_sz+1)
	jmp 1b
8:	lda #0
	rts
9:	lda #1
	rts
; void part_x(unsigned char f) : c_sx = c_dx * f / 256
	.global part_x,part_z
	.macro part d,s
	sta mos8(__rc4)
	ldx mos8(\d)
	jsr mulw
	stx mos8(\s)
	lda mos8(__rc4)
	ldx mos8(\d+1)
	jsr mulw
	clc
	adc mos8(\s)
	sta mos8(\s)
	txa
	adc #0
	sta mos8(\s+1)
	rts
	.endm
part_x:	part c_dx,c_sx
part_z:	part c_dz,c_sz
	.section .text.lines,"ax",@progbits
; the land: x grows by the same step from line to line, eight lines have one bank. 45 cycles a line
	.global land_lines,road_lines,road_pairs
	.macro land s
1:	lda mos8(r_b)
	sta line_b+\s*256,y
	lda mos8(r_h+1)
	sta line_x+\s*256,y
	lda mos8(r_h)
	clc
	adc mos8(r_g)
	sta mos8(r_h)
	lda mos8(r_h+1)
	adc mos8(r_g+1)
	sta mos8(r_h+1)
	iny
	tya
	and #7
	bne 1b
	inc mos8(r_b)
	iny
	cpy mos8(line1)
	beq 9f
	dey
	jmp 1b
9:	rts
	.endm
land_lines: ldy mos8(line0)
	lda mos8(set_)
	beq 2f
	jmp 3f
2:	land 1
3:	land 0
; the road, from near to far: the bend adds up twice, the last 56 lines bend more and more. n: 1 or 2 lines at once
	.macro road s,n
1:	cpx #56
	bcs 2f
	clc
	lda mos8(r_h)
	adc mos8(r_g)
	sta mos8(r_h)
	lda mos8(r_h+1)
	adc mos8(r_g+1)
	sta mos8(r_h+1)
2:	clc
	lda mos8(r_o)
	adc mos8(r_h)
	sta mos8(r_o)
	lda mos8(r_o+1)
	adc mos8(r_h+1)
	sta mos8(r_o+1)
	sta line_x+\s*256,y
	.if \n-1
	sta line_x+\s*256-1,y
	.endif
	lda mos8(r_o+2)
	adc mos8(r_s)
	sta mos8(r_o+2)
	and #1
	asl
	asl
	ora page,y
	sta line_p+\s*256,y
	.if \n-1
	sta line_p+\s*256-1,y
	.endif
	lda deep,x
	clc
	adc mos8(r_p)
	and #8
	beq 3f
	lda mos8(r_b+1)
	bne 4f
3:	lda mos8(r_b)
4:	sta line_b+\s*256,y
	.if \n-1
	sta line_b+\s*256-1,y
	dey
	dex
	.endif
	dey
	txa
	and #7
	bne 5f
	dec mos8(r_b)
	dec mos8(r_b+1)
5:	dex
	bmi 6f
	jmp 1b
6:	rts
	.endm
road_lines: ldy #199
	ldx #87
	lda mos8(set_)
	beq 7f
	jmp 8f
7:	road 1,1
8:	road 0,1
road_pairs: ldy #199
	ldx #87
	lda mos8(set_)
	beq 7f
	jmp 8f
7:	road 1,2
8:	road 0,2

	.section .tables,"a",@progbits
	.include "notes.s"
