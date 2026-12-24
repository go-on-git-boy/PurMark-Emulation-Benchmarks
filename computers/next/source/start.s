; start.s : ZX Spectrum Next: beginning, interrupt and the quick parts of the drawing. Program at 4000 to BFFF, pictures at 0000, screen at C000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_base,_sixty,_at_,_scale,_row,_span,_strip_,_line_,_blit,_gc,_gx0,_gx1,_gy,_gy1,_gstrip,_b_src,_b_x,_b_y,_b_w,_b_h,_b_skip,_b_red
	.macro nextreg r,v
	.db 0xED,0x91,r,v
	.endm
	.macro page6			; nextreg 0x56,a
	.db 0xED,0x92,0x56
	.endm
	.area _HEADER (ABS)
	.org 0x4000
	jp begin
begin:	di
	nextreg 7,3			; 28 MHz
	nextreg 0x50,2			; the pictures, bank 1
	nextreg 0x51,3
	nextreg 0x57,1
	ld sp,#0xFF00
	ld hl,#0xE000			; values
	ld de,#0xE001
	ld bc,#0x1EFF
	ld (hl),l
	ldir
	call table
	call _setup
	im 2
	ei
	jp _main_
table:	ld hl,#0xBE00
	ld a,h
	ld i,a
	ld b,#0
1$:	ld (hl),#0xBD
	inc hl
	djnz 1$
	ld (hl),#0xBD
	ld a,#0xC3
	ld (0xBDBD),a
	ld hl,#irq
	ld (0xBDBE),hl
	ret
; on the interrupted program's stack only the two bytes of the return: it may stand in the picture
irq:	ld (keepsp),sp
	ld sp,#irqstack
	keepall
	ld a,(_sixty)
	or a
	jr z,1$
	ld hl,#six
	inc (hl)
	ld a,(hl)
	cp #6
	jr c,1$
	ld (hl),#0
	jr 2$
1$:	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
2$:	backall
	ld sp,(keepsp)
	ei
	reti
	areas
	.area _DATA
keepsp:	.ds 2
six:	.ds 1
_sixty:	.ds 1
_base:	.ds 1
_b_src:	.ds 2
_b_x:	.ds 1
_b_y:	.ds 1
_b_w:	.ds 1
_b_h:	.ds 1
_b_skip: .ds 1
_b_red:	.ds 1
	.ds 120
irqstack:
	.area _CODE
; line a: its page, and h (l = 0) ; keeps b, c
line:	ld l,a
	and #31
	or #0xC0
	ld h,a
	ld a,l
	rlca
	rlca
	rlca
	and #7
	ld l,a
	ld a,(_base)
	add a,l
	page6
	ld l,#0
	ret
; u8* at_(u8 y): a, back in de
_at_:	call line
	ex de,hl
	ret
; u16 scale(u16 w, u8 b): w times b, / 256. hl, and b on the stack
_scale:	pop bc			; back to
	pop de			; e = b
	dec sp
	push bc
	ld a,e
	ld d,h			; high byte times b
	.db 0xED,0x30		; mul d,e
	ld b,d
	ld c,e
	ld d,l
	ld e,a
	.db 0xED,0x30
	ld l,d
	ld h,#0
	add hl,bc
	ex de,hl
	ret
_row:	ld a,(_gy)
	call line
	ld (keeps2),sp
	inc h			; the end of the line
	ld sp,hl
	ld a,(_gc)
	ld d,a
	ld e,a
	.rept 127
	push de
	.endm
	ld sp,(keeps2)
	dec h
	ld (hl),e
	inc l
	ld (hl),e
	ret
_span:	ld a,(_gy)
	call line
	ld a,(_gx0)
	ld l,a
	ld c,a
	ld a,(_gx1)
	sub c			; points less 1
	ld b,a
	ld a,(_gc)
	ld (hl),a
	ld a,b
	or a
	ret z
	ld d,h
	ld e,l
	inc e
	neg			; 256 - n LDIs to leave out, 2 bytes each
	ld c,a
	ld b,#0
	push hl
	ld h,b
	ld l,c
	add hl,hl
	ld bc,#ldis
	add hl,bc
	ex (sp),hl
	ret
ldis:	.rept 256
	ldi
	.endm
	ret
; four points wide, from gy to gy1
_strip_: ld a,(_gy)
	ld c,a
	ld a,(_gy1)
	sub c
	ret c
	inc a
	ld b,a			; lines
	ld a,(_gstrip)
	add a,a
	add a,a
	ld e,a			; x
1$:	ld a,c
	call line
	ld l,e
	ld a,c			; as many as are left in this page
	and #31
	neg
	add a,#32
	cp b
	jr c,2$
	ld a,b
2$:	ld d,a
	add a,c
	ld c,a
	ld a,b
	sub d
	push af			; left after this
	ld b,d
	ld a,(_gc)
3$:	ld (hl),a
	inc l
	ld (hl),a
	inc l
	ld (hl),a
	inc l
	ld (hl),a
	ld l,e
	inc h
	djnz 3$
	pop af
	ld b,a
	jr nz,1$
	ret
; a line, both ends in the picture
_line_:	ld a,(_gy)
	call line
	ld a,(_gx0)
	ld l,a
	ld e,a
	ld c,#0x2C		; inc l
	ld a,(_gx1)
	sub e
	jr nc,1$
	neg
	ld c,#0x2D		; dec l
1$:	ld d,a			; dx
	ld a,c
	ld (stepx1),a
	ld (stepx2),a
	ld a,(_gy)
	ld e,a
	ld bc,#down
	ld a,(_gy1)
	sub e
	jr nc,2$
	neg
	ld bc,#up
2$:	ld e,a			; dy
	ld (stepy1),bc
	ld (stepy2),bc
	ld a,d
	cp e
	jr c,steep
	ld b,d			; dx points and one
	inc b
	srl a
	ld c,a			; what is left until the next step down
ln3:	ld a,(_gc)
	ld (hl),a
stepx1:	inc l
	ld a,c
	sub e
	ld c,a
	jr nc,ln4
	add a,d
	ld c,a
	.db 0xCD		; call down or up
stepy1:	.dw 0
ln4:	djnz ln3
	ret
steep:	ld b,e
	inc b
	ld a,e
	srl a
	ld c,a
ln5:	ld a,(_gc)
	ld (hl),a
	.db 0xCD
stepy2:	.dw 0
	ld a,c
	sub d
	ld c,a
	jr nc,ln6
	add a,e
	ld c,a
stepx2:	inc l
ln6:	djnz ln5
	ret
down:	inc h
	bit 5,h
	ret z
	ld h,#0xC0
	ld a,#1
	jr turn
up:	dec h
	bit 6,h			; BF has bit 6 clear
	ret nz
	ld h,#0xDF
	ld a,#-1
turn:	push hl
	push bc
	ld l,a
	ld bc,#0x243B
	ld a,#0x56
	out (c),a
	inc b
	in a,(c)
	add a,l
	page6
	pop bc
	pop hl
	ret
; a picture: F0 is not drawn, 22 becomes b_red
_blit:	ld de,(_b_src)
1$:	ld a,(_b_y)
	call line
	ld a,(_b_x)
	ld l,a
	ld a,(_b_w)
	ld c,a
	ld a,(_b_red)
	cp #0x22
	jr nz,3$
	ex de,hl
	ld b,#0
	ld a,#0xF0
2$:	.db 0xED,0xA4		; LDIX: hl to de unless it is a
	inc c
	dec c
	jr nz,2$
	ex de,hl
	jr 6$
3$:	ld b,c
	ld c,a
4$:	ld a,(de)
	inc de
	cp #0xF0
	jr z,5$
	cp #0x22
	jr nz,7$
	ld a,c
7$:	ld (hl),a
5$:	inc l
	djnz 4$
6$:	ld a,(_b_skip)
	ld l,a
	ld h,#0
	add hl,de
	ex de,hl
	ld hl,#_b_y
	inc (hl)
	ld hl,#_b_h
	dec (hl)
	jr nz,1$
	ret
	.area _DATA
keeps2:	.ds 2
