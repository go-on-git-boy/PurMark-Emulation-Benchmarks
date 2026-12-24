; start.s : MSX turbo R: beginning, interrupt and the drawing. All of it runs in the memory (load.s brings it there): 4000 to BFFF program and pictures, C100 values, C800 pictures, F000 interrupt, to FEFF stack; 0000 to 3FFF 16 KB at a time of the drawn screens
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_shown,_music,_scale,_send,_ready,_cb,_wipe,_compare,_back,__mulint
	.globl _at_,_row,_span,_strip_,_line_,_blit,_gc,_gx0,_gx1,_gy,_gy1,_gstrip,_b_src,_b_x,_b_y,_b_w,_b_h,_b_skip,_b_red
	.globl _col8
_col8	=	0xC100
	.globl _spr_data
_spr_data =	0
	.area _HEADER (ABS)
	.org 0x4000
	jp begin
	.area _CODE
begin:	ld sp,#0xFF00		; the system's own memory is not needed any more
	ld hl,#0xC000
	ld de,#0xC001
	ld bc,#0x07FF
	ld (hl),l
	ldir
	ld hl,#0xF000
	ld a,h
	ld i,a
	ld b,#0
2$:	ld (hl),#0xF1
	inc hl
	djnz 2$
	ld (hl),#0xF1
	ld a,#0xC3
	ld (0xF1F1),a
	ld hl,#irq
	ld (0xF1F2),hl
	ld a,#12
	ld (seg2),a
	im 2
	call _setup
	ei
	jp _main_
irq:	keepall
	ld a,#12		; the program's second half may be away
	out (0xFE),a
	xor a			; status 0: the picture's end is taken note of
	out (0x99),a
	ld a,#0x8F
	out (0x99),a
	in a,(0x99)
	ld a,(_shown)
	out (0x99),a
	ld a,#0x82
	out (0x99),a
	ld a,#2			; and back to status 2
	out (0x99),a
	ld a,#0x8F
	out (0x99),a
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	ld a,(seg2)
	out (0xFE),a
	backall
	ei
	reti
_ready:	in a,(0x99)
	rrca
	jr c,_ready
	ret
_send:	in a,(0x99)
	rrca
	jr c,_send
	di
	ld a,#36
	out (0x99),a
	ld a,#0x91
	out (0x99),a
	ei
	ld hl,#_cb
	ld bc,#0x0B9B
	otir
	ret
; line a: its 16 KB of memory into 0000 to 3FFF, and hl. Memory 2 to 4: the picture being drawn, 5 to 7 and 8 to 10: what the V9958 has in its two
line:	ld l,a
	and #63
	ld h,a
	ld a,l
	rlca
	rlca
	and #3
	add a,#2
	ld (seg),a
	out (0xFC),a
	ld l,#0
	ret
; u8* at_(u8 y): a, back in de
_at_:	call line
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
	and #63
	neg
	add a,#64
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
	bit 6,h
	ret z
	ld h,#0
	ld a,(seg)
	inc a
	jr turn
up:	dec h
	bit 7,h
	ret z
	ld h,#63
	ld a,(seg)
	dec a
turn:	ld (seg),a
	out (0xFC),a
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
; all nine pieces to 0
_wipe:	ld a,#10
1$:	out (0xFC),a
	push af
	ld hl,#0
	ld de,#1
	ld bc,#0x3FFF
	ld (hl),l
	ldir
	pop af
	dec a
	cp #2
	jr nc,1$
	ret
; compares the 192 lines with what the hidden picture of the V9958 has, and sends the rest
_compare: xor a
cmp1:	ld (cy),a
	call line		; hl: the new line
	ld a,(_back)		; 3 or 6 further on is the old one, for that at 8000 to BFFF
	or a
	ld a,(seg)
	jr z,cq1
	add a,#3
cq1:	add a,#3
	ld (seg2),a
	out (0xFE),a
	ld a,h
	or #0x80
	ld d,a
	ld e,l
	di			; the old line is read as a stack
	ld (keeps2),sp
	ex de,hl
	ld sp,hl
	ex de,hl
cq2:	.rept 8			; the first point that differs
	pop de
	ld a,(hl)
	cp e
	jr nz,cq3
	inc l
	ld a,(hl)
	cp d
	jr nz,cq3
	inc l
	.endm
	jr nz,cq2
	ld sp,(keeps2)
	ei
cmp9:	ld a,(cy)
	inc a
	cp #192
	jp c,cmp1
	ld a,#12		; the program again
	ld (seg2),a
	out (0xFE),a
	ret
cq3:	ld sp,(keeps2)
	ei
	ld a,h
	or #0x80
	ld d,a
	ld e,l			; de: the old line
	ld a,#1
	ld (skipped),a
	ld a,(cy)		; line 10 of the V9958 is the first
	add a,#10
	ld (_cb+2),a
	rlca
	rlca
	and #3
	ld b,a
	ld a,(_back)
	ld (_cb+3),a
	add a,a
	add a,a
	or b
	di
	out (0x99),a
	ld a,#0x8E
	out (0x99),a
	ei
; here is a point that differs; how many of the same colour that differ follow? They go into the old line
piece:	ld c,l			; where it begins
	ld b,(hl)
pq1:	ld a,b
	ld (de),a
	inc e
	inc l
	jr z,pq2
	cp (hl)
	jr nz,pq2
	ld a,(de)
	cp b
	jr nz,pq1
pq2:	push de
	ld e,b
	ld d,#0xC1		; col8
	ld a,(de)
	ld b,a
	ld a,l
	sub c			; how many, 0 = 256
	jr z,pq3
	cp #20
	jr c,few
pq3:	ld (_cb+4),a		; a command of the V9958 fills them
	ld d,#0
	or a
	jr nz,pq5
	inc d
pq5:	ld a,d
	ld (_cb+5),a
	ld a,c
	ld (_cb),a
	ld a,b
	ld (_cb+8),a
	push hl
	call _send
	pop hl
	ld a,#1
	ld (skipped),a
	jr next
few:	ld d,b			; point by point
	ld b,a
	ld a,(skipped)		; does the address still fit?
	or a
	jr z,pq6
	xor a
	ld (skipped),a
	ld a,c
	di
	out (0x99),a
	ld a,(_cb+2)
	and #63
	or #64
	out (0x99),a
	ei
pq6:	ld a,d
pq7:	out (0x98),a
	djnz pq7
next:	pop de
	ld a,l
	or a
	jr z,cmp8
	ld a,(de)
	cp (hl)
	jr nz,piece
	ld a,#1
	ld (skipped),a
pq8:	inc e			; to the next one that differs
	inc l
	jr z,cmp8
	ld a,(de)
	cp (hl)
	jr z,pq8
	jp piece
cmp8:	jp cmp9
; u16 scale(u16 w, u8 b): w times b, / 256. hl, and b on the stack
_scale:	pop bc			; back to
	pop de			; e = b
	dec sp
	push bc
	ld a,e
	ld b,h
	ld c,l
	.db 0xED,0xC1		; mulub a,b
	ex de,hl
	.db 0xED,0xC9		; mulub a,c
	ld l,h
	ld h,#0
	add hl,de
	ex de,hl
	ret
__mulint: ld b,d
	ld c,e
	.db 0xED,0xC3		; muluw hl,bc
	ex de,hl
	ret
	areas
	.area _DATA
_cb:	.ds 11
keeps2:	.ds 2
seg:	.ds 1
seg2:	.ds 1
cy:	.ds 1
skipped: .ds 1
_b_src:	.ds 2
_b_x:	.ds 1
_b_y:	.ds 1
_b_w:	.ds 1
_b_h:	.ds 1
_b_skip: .ds 1
_b_red:	.ds 1
