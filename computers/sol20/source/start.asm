; start.asm : beginning and clock, Sol-20
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0x3FF0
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
	xor a			; the picture stands still; the tape recorders are off, their serial chip is the clock: 1200 bits a second, eleven bits a letter
	out (0xfe),a
	out (0xfa),a
	jp _main_
	SECTION code_compiler
	PUBLIC _poll,_tick,_tone,_half
; 109 letters a second go into nothing, and the chip keeps one in store. When the store is free, one is gone. Two are one tick
_poll:	push af
	in a,(0xfa)
	rlca
	jp nc,p1
	xor a
	out (0xfb),a
	push hl
	ld hl,odd
	ld a,(hl)
	xor 1
	ld (hl),a
	jp nz,p0
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
p0:	pop hl
p1:	pop af
	ret
; a short note, about 14 ms. The loudspeaker hangs on the line that says whether the processor listens to interrupts. Nothing interrupts here
_tone:	ld hl,(_half)
	ex de,hl
	ld hl,1190
t1:	ld b,d
	ld c,e
	ei
t2:	dec bc
	ld a,b
	or c
	jp nz,t2
	call _poll
	ld b,d
	ld c,e
	di
t3:	dec bc
	ld a,b
	or c
	jp nz,t3
	call _poll
	ld a,l
	sub e
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp c,t4
	ld a,l
	sub e
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp nc,t1
t4:	di
	ret
	SECTION shapes_page
	PUBLIC shapes
	ALIGN 8
shapes:	defb 0x20,0x5f,0x2d,0x3d,0x27,0x3a,0x22,0x23	; nothing, below, middle, both, above, above and below, upper two, all
	SECTION bss_compiler
_tick:	defs 2
_half:	defs 2
odd:	defs 1
