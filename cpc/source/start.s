; start.s : beginning, interrupt, sound and the copy to the screen, Amstrad CPC
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_crtc,_inks
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0x3ff0
	ld bc,#0x7f8d		; mode 1, memory instead of both ROMs
	out (c),c
	ld hl,#0x0100		; nothing in the memory of the game
	ld de,#0x0101
	ld bc,#0x2bff
	ld (hl),#0
	ldir
	ld a,#0xc3
	ld (0x38),a
	ld hl,#irq
	ld (0x39),hl
	call _setup
	im 1
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
nth:	.ds 1
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0x1000
; 300 times a second: the colours of the next part, and once a picture the clock and the tune
irq:	push af
	push bc
	push de
	push hl
	ld b,#0xf5		; the picture signal: count from there
	in a,(c)
	rra
	ld a,(nth)
	jr nc,1$
	ld a,#0xff
1$:	inc a
	cp #6
	jr c,2$
	ld a,#5
2$:	ld (nth),a
	ld c,a
	add a,a
	ld e,a
	ld d,#0
	ld hl,#_inks
	add hl,de
	ld a,c
	ld bc,#0x7f00
	ld e,(hl)
	out (c),c		; paper
	out (c),e
	inc hl
	ld e,(hl)
	ld c,#1
	out (c),c
	out (c),e
	inc c
	out (c),c
	out (c),e
	or a
	jr nz,3$
	push ix
	push iy
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop iy
	pop ix
3$:	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
; the screen 64 bytes wide and in the middle
_crtc:	ld bc,#0x7f10		; the border stays black
	out (c),c
	ld c,#0x54
	out (c),c
	ld bc,#0xbc01
	out (c),c
	ld bc,#0xbd20
	out (c),c
	ld bc,#0xbc02
	out (c),c
	ld bc,#0xbd2a
	out (c),c
	ret
; void ay(u8 r, u8 v): a, l, through the PPI
_ay:	ld b,#0xf4
	out (c),a
	ld bc,#0xf6c0
	out (c),c
	ld c,#0
	out (c),c
	ld b,#0xf4
	out (c),l
	ld bc,#0xf680
	out (c),c
	ld c,#0
	out (c),c
	ret
; 172 lines from line 26 of the screen on. A byte becomes two: the left four points in colour 1, the right four in colour 2 (they look the same)
_copy_out: push ix
	ld ix,#_buf
	ld de,#0xc000+192+0x1000	; row 3, line 2
	ld b,#172
1$:	push bc
	push de
	push ix
	pop hl
	ld c,#0xf0
	ld b,#8
2$:
	.rept 4
	ld a,(hl)
	and c
	ld (de),a
	xor (hl)
	inc e
	ld (de),a
	inc de
	inc hl
	.endm
	djnz 2$
	push hl
	pop ix
	pop de
	ld a,d			; a line down
	add a,#8
	ld d,a
	jr nc,3$
	ld a,e
	add a,#64
	ld e,a
	ld a,d
	adc a,#0xc0
	ld d,a
3$:	pop bc
	djnz 1$
	pop ix
	ret
