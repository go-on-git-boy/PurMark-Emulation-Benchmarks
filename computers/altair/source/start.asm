; start.asm : beginning, Altair 8800
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0x3ff0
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
	ld a,3			; the serial card 88-2SIO, first line: eight bits, one stop bit
	out (0x10),a
	ld a,0x15
	out (0x10),a
	jp _main_
	SECTION code_compiler
	PUBLIC _now
; the computer has no clock: one 60th of a second is waited here, 1387 times 24 steps of a processor with 2 MHz
_now:	ld bc,1384
n1:	dec bc
	ld a,b
	or c
	jp nz,n1
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ret
	SECTION shapes_page
	PUBLIC shapes
	ALIGN 8
shapes:	defb 0x20,0x5f,0x2d,0x3d,0x27,0x3a,0x22,0x23	; nothing, below, middle, both, above, above and below, upper two, all
	SECTION bss_compiler
	PUBLIC _tick
_tick:	defs 2
