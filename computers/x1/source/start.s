; start.s : beginning, clock, sound and the copy to the screen, Sharp X1
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_outp,_plane,_wide,_rowfill,_poll
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0x3ff0
	ld bc,#0x1e00		; memory instead of the ROM
	out (c),a
	ld hl,#0x0100		; nothing in the memory of the game
	ld de,#0x0101
	ld bc,#0x2bff
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
was:	.ds 1
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0x1000
; the X1 has no interrupt from the picture: the game looks often enough whether a picture has ended, that is the clock, and plays the tune
_poll:	push af
	push bc
	ld bc,#0x1a01
	in a,(c)
	and #0x80
	ld b,a
	ld a,(was)
	cp b
	jr z,1$
	ld a,b
	ld (was),a
	or a
	jr nz,1$		; from "picture" to "no picture"
	push de
	push hl
	push ix
	push iy
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop iy
	pop ix
	pop hl
	pop de
1$:	pop bc
	pop af
	ret
; void ay(u8 r, u8 v): a, l
_ay:	ld bc,#0x1c00
	out (c),a
	ld b,#0x1b
	out (c),l
	ret
; void outp(u16 port, u16 v)
_outp:	ld b,h
	ld c,l
	out (c),e
	ret
; void rowfill(u16 port, u16 v): 32 bytes
_rowfill: ld b,h
	ld c,l
	.rept 32
	out (c),e
	inc bc
	.endm
	ret
; void plane(u16 at, u16 v): 16 KB
_plane:	ld b,h
	ld c,l
	ld hl,#0x4000
1$:	out (c),e
	inc bc
	dec hl
	ld a,l
	and #31
	call z,_poll
	ld a,h
	or l
	jr nz,1$
	ret
; 40 letters, 25 rows of 8 lines, no text over the picture
_wide:	ld bc,#0x1a03
	ld a,#0x82
	out (c),a
	ld a,#0x0d
	out (c),a
	ld hl,#crt
	ld d,#0
1$:	ld bc,#0x1800
	out (c),d
	inc c
	ld a,(hl)
	inc hl
	out (c),a
	inc d
	ld a,d
	cp #14
	jr nz,1$
	ld bc,#0x2000		; colour and letters of the text
	ld de,#0x2000
2$:	ld a,b
	and #0x10
	jr z,3$
	ld a,#0x20
	jr 4$
3$:	ld a,#7
4$:	out (c),a
	inc bc
	ld a,b
	cp #0x38
	jr nz,2$
	ld bc,#0x1300		; the picture behind the text
	xor a
	out (c),a
	ret
crt:	.db 0x37,0x28,0x2d,0x34,0x1f,0x02,0x19,0x1c,0,7,0,0,0,0
; 172 lines from line 14 of the screen on, to the green plane
_copy_out: ld hl,#_buf
	ld de,#0xc000+44+0x3000	; row 1, line 6, 4 letters in
	ld a,#172
1$:	push af
	call _poll
	ld b,d
	ld c,e
	.rept 32
	inc b
	outi
	inc bc
	.endm
	ld a,d			; a line down
	add a,#8
	ld d,a
	jr nc,2$
	ld a,e
	add a,#40
	ld e,a
	ld a,d
	adc a,#0xc0
	ld d,a
2$:	pop af
	dec a
	jp nz,1$
	ret
