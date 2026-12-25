; start.s : beginning, interrupt and the copy to the screen, Sony SMC-777. The program is in the memory from 0100 on, the screen memory is behind the ports 80 to FF
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_old,_copy_out,_wipe,_outp,_out16,_bands,_which
_buf	= 0xa000		; 172 lines of 32 bytes
_old	= 0xb600		; what the screen shows
_bands	= 0xcc00		; for each kind of line 16 times two bytes: four points
_which	= 0xcd00		; the kind of each line, times 32
	.area _HEADER (ABS)
	.org 0x0100
	di
	ld sp,#0x7ffe
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0f00
	ld (hl),#0
	ldir
	ld a,#0xc3
	ld (0x38),a
	ld hl,#irq
	ld (0x39),hl
	im 1
	call _setup
	ei
	jp _main_
irq:	keepall
	exx
	push bc
	push de
	push hl
	in a,(0x21)		; the picture's own sign
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop hl
	pop de
	pop bc
	exx
	backall
	ei
	reti
	areas
; void outp(u8 port, u8 v)
_outp:	ld c,a
	out (c),l
	ret
; void out16(u16 port, u8 v)
_out16:	ld b,h
	ld c,l
	ld hl,#2
	add hl,sp
	ld a,(hl)
	out (c),a
	pop hl
	inc sp
	jp (hl)
; bc = port of the first byte in line a of the picture: 14 lines further down, 16 bytes further right. The lines of a group of eight lie 1000 apart, the groups 160
port:	add a,#14
	ld l,a
	and #7
	rlca
	rlca
	rlca
	rlca
	or #0x80
	ld c,a
	ld a,l
	rrca
	rrca
	rrca
	and #31
	ld h,#0
	ld l,a
	push de
	add hl,hl		; times 160
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld d,h
	ld e,l
	add hl,hl
	add hl,hl
	add hl,de
	ld de,#16
	add hl,de
	pop de
	ld b,l
	ld a,c
	or h
	ld c,a
	ret
; void wipe(void) : every line in its colour for "no point"
_wipe:	xor a
1$:	push af
	call port
	pop af
	push af
	ld l,a
	ld h,#0xcd
	ld l,(hl)
	ld h,#0xcc
	ld a,(hl)
	ld d,#128
2$:	out (c),a
	inc b
	jr nz,3$
	inc c
3$:	dec d
	jr nz,2$
	pop af
	inc a
	cp #172
	jr nz,1$
	ret
; 32 bytes a line, 172 lines. Only what has changed goes to the screen: 4 bytes there for each byte here
_copy_out: ld de,#_buf
	xor a
cl1:	push af
	ld l,a
	ld h,#0xcd
	ld a,(hl)
	ld (k1+1),a
	ld (k2+1),a
	pop af
	push af
	call port
	ld h,#0x16		; the distance of the two pictures
	ld a,d
	add a,h
	ld h,a
	ld l,e
cl2:	ld a,(de)
	cp (hl)
	jp nz,ch5
	ld a,b
	add a,#4
	ld b,a
	jr c,ch6
ch3:	inc hl
	inc de
	ld a,e
	and #31
	jp nz,cl2
	pop af
	inc a
	cp #172
	jp nz,cl1
	ret
ch6:	inc c
	jp ch3
ch5:	ld (hl),a
	push hl
	rrca
	rrca
	rrca
	and #0x1e
k1:	or #0
	ld l,a
	ld h,#0xcc
	ld a,(hl)
	out (c),a
	inc l
	inc b
	ld a,(hl)
	out (c),a
	inc b
	ld a,(de)
	add a,a
	and #0x1e
k2:	or #0
	ld l,a
	ld a,(hl)
	out (c),a
	inc l
	inc b
	ld a,(hl)
	out (c),a
	pop hl
	inc b
	jp nz,ch3
	jp ch6
	.area _DATA
_tick:	.ds 2
