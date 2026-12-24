; start.s : beginning, interrupt and the way to the video chip, MSX
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_vreg,_vfill_,_fv,_names
	.area _HEADER (ABS)
	.org 0x4000
	.ascii "AB"
	.dw start
	.dw 0,0,0,0,0,0
start:	di
	ld sp,#0xf37f
	in a,(0xa8)		; the second half of the cartridge at 0x8000: the same slot as this half
	rrca
	rrca
	and #3
	ld c,a
	ld b,#0
	ld hl,#0xfcc1
	add hl,bc
	ld a,(hl)
	and #0x80
	or c
	ld c,a
	inc hl
	inc hl
	inc hl
	inc hl
	ld a,(hl)
	and #0x0c
	or c
	ld h,#0x80
	call 0x0024
	di
	ld hl,#0xc000		; nothing in the memory of the game
	ld de,#0xc001
	ld bc,#0x3000
	ld (hl),#0
	ldir
	call _setup
	ld a,#0xc3
	ld hl,#irq
	ld (0xfd9f),a
	ld (0xfda0),hl
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0xc000
; the system's own interrupt comes here 60 times a second, after it has kept the registers
irq:	push af
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop af
	ret
; void ay(u8 r, u8 v): a, l
_ay:	out (0xa0),a
	ld a,l
	out (0xa1),a
	ret
; void vreg(u8 r, u8 v)
_vreg:	ld h,a
	di
	ld a,l
	out (0x99),a
	ld a,h
	or #0x80
	ei
	out (0x99),a
	ret
; hl: address to write to
vat:	di
	ld a,l
	out (0x99),a
	ld a,h
	or #0x40
	ei
	out (0x99),a
	ret
; void vfill(u16 at, u16 n, u8 v): hl, de, on the stack (taken away here)
_vfill_: call vat
1$:	ld a,(_fv)
	out (0x98),a
	dec de
	ld a,d
	or e
	jr nz,1$
	ret
; the numbers of the letters one after the other, and no sprites
_names:	ld hl,#0x3800
	call vat
	ld bc,#768
	xor a
1$:	out (0x98),a
	inc a
	nop
	nop
	dec c
	jp nz,1$
	djnz 1$
	ld hl,#0x3b00
	call vat
	ld a,#208
	out (0x98),a
	ret
; 172 lines, from line 8 of the screen on: eight lines of a letter after each other
_copy_out: ld hl,#0x0100
	call vat
	ld hl,#_buf
	ld de,#32
	ld c,#0x98
	ld b,#21		; rows of letters
1$:	push bc
	ld b,#32
2$:	push hl
	.rept 7
	ld a,(hl)
	out (0x98),a
	add hl,de
	.endm
	ld a,(hl)
	out (0x98),a
	pop hl
	inc hl
	djnz 2$
	ld bc,#224
	add hl,bc
	pop bc
	djnz 1$
	ld b,#32		; and half a row
3$:	push hl
	.rept 3
	ld a,(hl)
	out (0x98),a
	add hl,de
	.endm
	ld a,(hl)
	out (0x98),a
	xor a
	.rept 4
	out (0x98),a
	nop
	nop
	nop
	nop
	.endm
	pop hl
	inc hl
	djnz 3$
	ret
