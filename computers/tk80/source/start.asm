; start.asm : beginning, NEC TK-80 with the picture unit TK-80BS
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0xcff0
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
	jp _main_
	SECTION code_compiler
	PUBLIC _now
; the computer has no clock: one 60th of a second is waited here, 691 times 24 steps of a processor with 1 MHz
_now:	ld bc,691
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
	ALIGN 16
shapes:	defb 0x20,0x2c,0x2e,0x5f,0x27,0x5d,0x2f,0x4a,0x27,0x58,0x5b,0x4c,0x22,0x37,0x46,0x23	; space , . _ ' ] / J ' X [ L " 7 F #
	SECTION bss_compiler
	PUBLIC _tick
_tick:	defs 2
