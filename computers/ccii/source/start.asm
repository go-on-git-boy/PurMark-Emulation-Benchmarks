; start.asm : beginning, clock and the copy to the screen, Compucolor II
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0xc000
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
	ld a,0x7f		; the cursor out of the picture
	out (0x6c),a
	ld a,1			; the chip for clocks and lines: from the beginning, without interrupts
	out (4),a
	xor a
	out (4),a
	ld a,5			; asked are its first clock and the wire of the blinking
	out (8),a
	ld a,250
	out (9),a
	jp _main_
	SECTION code_compiler
	PUBLIC _poll,_copy_out,_tick,_fore,_back
; the wire of the blinking gives a sign every 32 pictures, 60 of them a second: that is the clock. Between two signs the clock of the chip counts, 250 steps of 64 millionths of a second, and waits where it is too fast
_poll:	push af
	IFDEF TAP
	in a,(0x70)
	ENDIF
	in a,(2)
	cp 0xc7
	jp z,p2
	cp 0xd7
	jp z,p3
	pop af
	ret
p2:	push hl
	ld hl,part
	ld a,(hl)
	cp 31
	jp nc,p4
	inc (hl)
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
p4:	ld a,250
	out (9),a
	pop hl
	pop af
	ret
p3:	push hl
	push de
	ld hl,part
	ld a,32
	sub (hl)
	ld (hl),0
	ld e,a
	ld d,0
	ld hl,(_tick)
	add hl,de
	ld (_tick),hl
	pop de
	jp p4
	MACRO block
	LOCAL dark
	add a,a
	ld (hl),c
	jp nc,dark
	ld (hl),b
dark:	inc l
	inc l
	ENDM
_copy_out: ld hl,0x6001
	ld de,_buf
	xor a
c1:	ld (line),a
	call _poll
	push hl
	ld hl,_fore
	add a,l
	ld l,a
	jp nc,c2
	inc h
c2:	ld b,(hl)
	ld a,l
	add a,32
	ld l,a
	jp nc,c3
	inc h
c3:	ld c,(hl)
	pop hl
c4:	ld a,(de)
	inc de
	block
	block
	block
	block
	block
	block
	block
	block
	ld a,l
	and 0x7f
	cp 1
	jp nz,c4
	cp l
	jp nz,c5
	inc h
c5:	ld a,(line)
	inc a
	cp 31
	jp nz,c1
	ret
	SECTION bss_compiler
_tick:	defs 2
part:	defs 1
line:	defs 1
_fore:	defs 32
_back:	defs 32
