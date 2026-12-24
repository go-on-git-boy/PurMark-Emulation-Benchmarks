; start.s : beginning, interrupt and the copy to the screen, Amstrad PCW
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_wide,_beep_
	.area _HEADER (ABS)
	.org 0x0000
	jp begin
	.org 0x0038
; 300 times a second. The count in the chip says how many it were. The copy uses the stack pointer for something else, so this has a stack of its own
irq:	ld (keepsp),sp
	ld sp,#0xef00
	keepall
	exx
	push bc
	push de
	push hl
	in a,(0xf4)
	and #15
	jr z,3$
	ld b,a
1$:	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld a,(sixth)
	inc a
	cp #6
	jr c,2$
	xor a
2$:	ld (sixth),a
	jr nz,4$
	push bc
	call _music
	pop bc
4$:	djnz 1$
3$:	pop hl
	pop de
	pop bc
	exx
	backall
	ld sp,(keepsp)
	ei
	ret
begin:	di
	ld sp,#0x7ff0
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x7ffe
	ld (hl),#0
	ldir
	xor a
	out (0xf6),a
	ld a,#12		; silence
	out (0xf8),a
	call _setup
	ld a,#0x6f		; the table with the place of every line is at DE00
	out (0xf5),a
	ld a,#0x40
	out (0xf7),a
	ld a,#7
	out (0xf8),a
	im 1
	in a,(0xf4)
	ei
	jp _main_
	.area _HOME
	areas
	.area _DATA
keepsp:	.ds 2
sixth:	.ds 1
	.area _CODE
_buf	= 0x6000
_wide	= 0x7600		; every byte with its points twice as wide: left halves, then right halves
screen	= 0x8000
_beep_:	out (0xf8),a
	ret
; 172 lines, from line 40 of the screen on, the lines of a row of letters lie together: a byte in eight
_copy_out: ld (oldsp),sp
	ld de,#_buf
	ld hl,#screen+5*720+13*8
	ld sp,#8
	ld a,#172
1$:	ex af,af'
	.rept 32
	ld a,(de)
	inc e
	ld c,a
	ld b,#>_wide
	ld a,(bc)
	ld (hl),a
	add hl,sp
	inc b
	ld a,(bc)
	ld (hl),a
	add hl,sp
	.endm
	ld a,e
	or a
	jr nz,2$
	inc d
2$:	ld bc,#1-512		; the next line of the same letters
	ld a,l
	inc a
	and #7
	jr nz,3$
	ld bc,#720-7-512
3$:	add hl,bc
	ex af,af'
	dec a
	jp nz,1$
	ld sp,(oldsp)
	ret
	.area _DATA
oldsp:	.ds 2
	.area _CODE
