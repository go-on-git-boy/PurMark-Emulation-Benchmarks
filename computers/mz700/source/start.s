; start.s : beginning, interrupt and the copy to the screen, Sharp MZ-700
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out
	.area _HEADER (ABS)
	.org 0x1200
	di
	ld sp,#0xd000
	out (0xe3),a		; screen and ports
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x1fff
	ld (hl),#0
	ldir
	ld a,#0xc3		; the ROM goes on here when the clock interrupts
	ld (0x1038),a
	ld hl,#irq
	ld (0x1039),hl
	im 1
	call _setup
	ei
	jp _main_
	areas
_buf	= 0x6800
irq:	keepall
	ld a,#23		; counts again
	ld (0xe006),a
	xor a
	ld (0xe006),a
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	ret
	.macro cell
	xor a
	rlc b
	rla
	rlc b
	rla
	rlc c
	rla
	rlc c
	rla
	add a,#<signs
	ld e,a
	ld a,(de)
	ld (hl),a
	inc hl
	.endm
_copy_out: push ix
	ld ix,#_buf
	ld hl,#0xd000
	ld d,#>signs
	ld a,#24
2$:	push af
	ld a,#STRIDE
1$:	push af
	ld b,0(ix)
	ld c,STRIDE(ix)
	inc ix
	cell
	cell
	cell
	cell
	pop af
	dec a
	jp nz,1$
	ld bc,#STRIDE
	add ix,bc
	pop af
	dec a
	jp nz,2$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x1270
signs:	; upper left 1, upper right 2, lower left 4, lower right 8
	.db 0xf0,0xf8,0xf4,0xfc,0xf2,0xfa,0xf6,0xfe,0xf1,0xf9,0xf5,0xfd,0xf3,0xfb,0xf7,0xff
	.area _CODE
