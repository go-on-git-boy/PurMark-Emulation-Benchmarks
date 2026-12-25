; start.s : beginning, clock and the copy to the screen, Kaypro II
	.module start
	.globl _main_,_buf,_copy_out,_tick,_poll,_setup
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0xfff0
	ld hl,#0x7800		; nothing in the memory of the game
	ld de,#0x7801
	ld bc,#0x07ff
	ld (hl),#0
	ldir
	in a,(0x1c)		; the ROM and the picture below 4000 (hexadecimal), drives off
	or #0xc3
	out (0x1c),a
	ld a,#6			; the serial line is the clock: 600 bits a second, ten a letter
	out (0),a
	ld hl,#line
	ld bc,#0x0906
	otir
	call _setup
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
line:	.db 0x18,4,0x44,3,0xc0,1,0,5,0x68	; the serial chip: eight bits, one stop, no interrupts, sending
; sixty letters a second go out on the serial line, and the chip keeps one in store. When the store is free, a sixtieth of a second has gone
_poll:	push af
	in a,(6)
	and #4
	jr z,1$
	xor a
	out (4),a
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
1$:	pop af
	ret
	.macro cell
	xor a
	rl c
	rla
	rl b
	rla
	or #0xf0
	exx
	ld l,a
	ld a,(hl)
	ld (de),a
	inc de
	exx
	.endm

; two lines of blocks make a line of letters
_copy_out: push ix
	ld ix,#_buf
	exx
	ld h,#>signs
	ld de,#0x3000
	exx
	ld e,#23
1$:	call _poll
	ld d,#10
2$:	ld c,0(ix)
	ld b,10(ix)
	inc ix
	cell
	cell
	cell
	cell
	cell
	cell
	cell
	cell
	dec d
	jp nz,2$
	ld bc,#10
	add ix,bc
	exx
	ld a,e
	add a,#48
	ld e,a
	jr nc,3$
	inc d
3$:	exx
	dec e
	jp nz,1$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x77f0
signs:	.db 32,111,34,56	; nothing, lower block, upper block, both
