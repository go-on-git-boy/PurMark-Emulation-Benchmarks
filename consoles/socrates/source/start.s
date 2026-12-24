; start.s : beginning, interrupt and change of the program, VTech Socrates. Every 16 KB of the cartridge begin with this
	.module start
	.include "size.inc"
	.globl _main_,_setup,_music
	.globl _tick,_ch,_ck,_fps,_low,_stage,_base,_shown,_next,_outp,_font8
; the console's memory: pictures at 0000 and 8000 (228 lines of 128 bytes), palette at F800. Between them, at 7200, our variables.
; 8000 to BFFF always show the memory from 4000 on, so the variables are at B200 to BFBF. C000 to FFFF show the part that is drawn on
_tick	= 0xb200
_ch	= 0xb202
_ck	= 0xb204
_fps	= 0xb206
_low	= 0xb20e
_stage	= 0xb212
_base	= 0xb213		; for port 8: the picture that is drawn on
_shown	= 0xb214
isp	= 0xb216
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0xbfc0
	ld a,#1
	out (8),a
	ld hl,#0xb200
	ld de,#0xb201
	ld bc,#0x1ff
	ld (hl),#0
	ldir
enter:	ld sp,#0xbfc0		; the memory of this program
	ld hl,#0xb800
	ld de,#0xb801
	ld bc,#0x5ff
	ld (hl),#0
	ldir
	call _setup
	ld a,#0x41
	ld i,a
	im 2
	ei
	jp _main_
_next:	ld a,(_tick)		; right after the picture's end
	ld b,a
1$:	ld a,(_tick)
	cp b
	jr z,1$
	di
	ld hl,#_stage
	inc (hl)
	ld a,(hl)
	cp #5
	jr c,2$
	xor a
2$:	or #0x10
	out (0),a		; from here on the same bytes in another 16 KB
	jr enter
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
	.org 0x4100
	.rept 257
	.db 0x42
	.endm
	.org 0x4242
	ld (isp),sp		; a stack of its own: the drawing uses sp to fill
	ld sp,#0xb400
	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld a,(_shown)
	out (0x21),a
	call _music
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ld sp,(isp)
	ei
	ret
	.org 0x4300		; which half of a byte stays
	.globl keep
keep:	.db 0xff
	.rept 15
	.db 0xf0
	.endm
	.rept 15
	.db 0x0f
	.rept 15
	.db 0
	.endm
	.endm
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
