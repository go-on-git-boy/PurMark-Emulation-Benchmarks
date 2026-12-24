; start.s : beginning, waiting, tone and the copy to the screen, Camputers Lynx 96K
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_wait,_buf,_planes,_tone,_half,_mode,_dark
	.area _HEADER (ABS)
	.org 0x6800
	di			; and it stays so
	ld bc,#0xffff
	ld a,#0x10		; our own memory everywhere, no ROM
	out (c),a
	ld sp,#0x6000
	xor a
	out (0x80),a
	ld a,#12		; the screen from its first line on
	out (0x86),a
	xor a
	out (0x87),a
	ld a,#13
	out (0x86),a
	xor a
	out (0x87),a
	ld hl,#0xc000		; nothing in the memory of the game
	ld de,#0xc001
	ld bc,#0x17ff
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	areas
_buf	= 0x2000
LINES	= 172
TOP	= 32*38			; the lines above the picture
_wait:	ld bc,#615		; a 250th of a second with 4 MHz
1$:	dec bc
	ld a,b
	or c
	jr nz,1$
	ret
_tone:	ld hl,#2400		; about 16 ms
	ld de,(_half)
1$:	ld b,d
	ld c,e
2$:	dec bc
	ld a,b
	or c
	jr nz,2$
	ld a,(level)
	xor #0x30
	ld (level),a
	out (0x84),a
	or a
	sbc hl,de
	jr nc,1$
	xor a
	ld (level),a
	out (0x84),a
	ret
; the picture to the three planes. While a plane is chosen everything written goes there: no use of the stack and of our own data
_planes: push ix
	ld a,#0x20		; the processor may write to the screen
	out (0x80),a
	ld ix,#_mode		; blue: bank 2, A000
	ld a,#0x13
	ld de,#0xa000+TOP
	ld iy,#1$
	jr plane
1$:	ld ix,#_mode+LINES	; red: bank 2, C000
	ld a,#0x13
	ld de,#0xc000+TOP
	ld iy,#2$
	jr plane
2$:	ld ix,#_mode+LINES*2	; green: bank 3, C000
	ld a,#0x15
	ld de,#0xc000+TOP
	ld iy,#3$
	jr plane
3$:	xor a
	out (0x80),a
	ld hl,#_mode		; what was filled stays so
	ld bc,#LINES*3
4$:	ld a,(hl)
	cp #3
	jr nz,5$
	ld (hl),#0
5$:	inc hl
	dec bc
	ld a,b
	or c
	jr nz,4$
	pop ix
	ret
plane:	ld bc,#0xffff
	out (c),a
	ld hl,#_buf
	exx
	ld b,#LINES
1$:	ld a,(ix)
	inc ix
	exx
	or a
	jr z,2$
	dec a
	jr z,3$
	dec a
	jp z,4$
	ld a,#0xff
	.rept 32
	ld (de),a
	inc de
	.endm
	ld bc,#32
	add hl,bc
	jp 5$
2$:	ld bc,#32
	add hl,bc
	ex de,hl
	add hl,bc
	ex de,hl
	jp 5$
3$:	.rept 32
	ldi
	.endm
	jp 5$
4$:	.rept 32
	ld a,(hl)
	cpl
	ld (de),a
	inc hl
	inc de
	.endm
5$:	exx
	dec b
	jp nz,1$
	exx
	ld bc,#0xffff
	ld a,#0x10
	out (c),a
	jp (iy)
_dark:	ld a,#0x20		; all three planes empty
	out (0x80),a
	ld a,#0x17
	ld bc,#0xffff
	out (c),a
	ld hl,#0xa000
	ld bc,#0x4000
1$:	ld (hl),#0
	inc hl
	dec bc
	ld a,b
	or c
	jr nz,1$
	dec bc
	ld a,#0x10
	out (c),a
	xor a
	out (0x80),a
	ret
	.area _DATA
level:	.ds 1
	.area _CODE
