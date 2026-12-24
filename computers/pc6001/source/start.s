; start.s : beginning, interrupts and the copy to the screen, NEC PC-6001
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music
	.area _HEADER (ABS)
	.org 0x9a00
	ld sp,#0xf400		; the cartridge comes here after unpacking
	ld hl,#0xec00
	ld de,#0xec01
	ld bc,#0x07ff
	ld (hl),#0
	ldir
	ld hl,#0xff00		; 6: the clock, all others: the keyboard and what goes with it
	ld b,#128
1$:	ld (hl),#<other
	inc hl
	ld (hl),#>other
	inc hl
	djnz 1$
	ld hl,#irq
	ld (0xff06),hl
	ld a,#0xff
	ld i,a
	im 2
	call _setup
	ei
	jp _main_
	areas
other:	push af
	in a,(0x90)
	pop af
	ei
	ret
irq:	push hl			; 487.5 times a second, 50 of them count
	push af
	ld hl,#part
	ld a,(hl)
	add a,#8
	cp #78
	jr nc,2$
	ld (hl),a
	pop af
	pop hl
	ei
	ret
2$:	sub #78
	ld (hl),a
	pop af
	pop hl
	keepall
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	ret
_buf	= 0xfa00
	.include "quad.s"
	.area _DATA
part:	.ds 1
	.area _CODE
