; start.asm : beginning, clock and the copy to the screen, DAI
	SECTION code_start
	EXTERN _main_,_setup,_buf
	di
	ld sp,0x1000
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
	ld a,0xc3		; the first interrupt goes to 0000
	ld (0),a
	ld hl,beat
	ld (1),hl
	ld a,0x09		; the chip for clocks and lines: from the beginning, and it says itself which interrupt it is
	ld (0xff04),a
	ld a,0x01		; only its first clock
	ld (0xff08),a
	ld a,156
	ld (0xff09),a
	call _setup
	ei
	jp _main_
; the clock counts 156 steps of 64 millionths of a second and is wound up again: with the way to here a hundredth
beat:	push af
	ld a,156
	ld (0xff09),a
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
	pop af
	ei
	ret
	SECTION code_compiler
	PUBLIC _copy_out,_tick,_now_
_now_:	di
	ld hl,(_tick)
	ei
	ret
	MACRO block
	ld a,(de)
	ld (hl),a
	inc e
	dec hl
	dec hl
	ENDM
; 56 lines of eight bytes, in the picture from right to left and each followed by one that stays 0
_copy_out: ld hl,0xbfff-48-4
	ld de,_buf
	ld a,56
c1:	push af
	block
	block
	block
	block
	block
	block
	block
	block
	ld bc,-8
	add hl,bc
	ld a,e
	or a
	jp nz,c2
	inc d
c2:	pop af
	dec a
	jp nz,c1
	ret
	SECTION bss_compiler
_tick:	defs 2
