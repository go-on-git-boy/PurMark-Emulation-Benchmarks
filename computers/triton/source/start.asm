; start.asm : beginning, waiting and the copy to the screen, Triton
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
	xor a			; no tone
	out (7),a
	ld c,0x0c		; the screen empty, the cursor into its first line
	call order
	ld b,15			; and down into the last one
s2:	ld c,0x0a
	call order
	dec b
	jp nz,s2
	jp _main_
order:	ld a,c			; an order for the chip of the screen, then a pause of an eighth of a second
	out (5),a
	or 0x80
	out (5),a
	ld a,c
	out (5),a
	ld hl,10400
o1:	dec hl
	ld a,h
	or l
	jp nz,o1
	ret
	SECTION code_compiler
	PUBLIC _copy_out,_tick,_wait,_beep
_wait:	ld a,199		; a 250th of a second, 2 MHz: 40 clocks each time round
w1:	push hl
	pop hl
	dec a
	nop
	jp nz,w1
	ret
	MACRO two
	LOCAL up,both,low,out
	ld a,b
	add a,a
	ld b,a
	ld a,c
	jp c,up
	add a,a
	ld c,a
	jp c,low
	ld (hl),0x20
	jp out
low:	ld (hl),0x19
	jp out
up:	add a,a
	ld c,a
	jp c,both
	ld (hl),0x18
	jp out
both:	ld (hl),0x7a
out:	inc hl
	ENDM
_copy_out: ld a,(_beep)
	out (7),a
	ld hl,0x1000
	ld de,_buf
c1:	ld a,(de)
	ld b,a
	ld a,e
	add a,8
	ld e,a
	ld a,(de)
	ld c,a
	ld a,e
	sub 7
	ld e,a
	two
	two
	two
	two
	two
	two
	two
	two
	ld a,e
	and 7
	jp nz,c1
	ld a,e
	add a,8
	ld e,a
	cp 240
	jp nz,c1
	xor a
	out (7),a
	ret
	SECTION bss_compiler
_tick:	defs 2
_beep:	defs 1
