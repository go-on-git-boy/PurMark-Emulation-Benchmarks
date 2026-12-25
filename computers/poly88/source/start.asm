; start.asm : beginning and clock, Poly-88
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0x6000
	ld hl,CLEAR_FROM	; nothing in the memory of the game
	ld de,CLEAR_TO
s1:	ld (hl),0
	inc hl
	ld a,l
	cp e
	jp nz,s1
	ld a,h
	cp d
	jp nz,s1
	ld a,0x17		; the serial line is the clock: 600 bits a second, ten bits a letter
	out (4),a
	xor a
	out (1),a
	out (1),a
	out (1),a
	ld a,0x40
	out (1),a
	ld a,0x4e
	out (1),a
	ld a,0x31
	out (1),a
	jp _main_
	SECTION code_compiler
	PUBLIC _poll,_tick
; 55 letters a second go out on the line, and the chip keeps one in store. When the store is free, a 55th of a second has gone
_poll:	push af
	in a,(1)
	rrca
	jp nc,p1
	xor a
	out (0),a
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
p1:	pop af
	ret
	SECTION shapes_page
	PUBLIC shapes
	ALIGN 8
shapes:	defb 0x3f,0x36,0x2d,0x24,0x1b,0x12,0x09,0	; the card has signs of two by three blocks, a 0 is lit
	SECTION bss_compiler
_tick:	defs 2
