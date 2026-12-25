; start.asm : beginning, clock, tone and the copy to the screen, Interact and Hector 1
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0x8000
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
	ld a,0x38		; place 3000 shall give the counter of the lines
	ld (0x3000),a
	ld h,TABLE/256		; two blocks of one byte as four points: 4 tables of 256
	ld b,4
s2:	ld l,0
s3:	ld a,l
	ld c,b
s4:	dec c			; the two bits to the bottom
	jp z,s5
	rrca
	rrca
	jp s4
s5:	ld c,0
	rrca
	jp nc,s6
	ld c,0xf0		; bit 0: the right block
s6:	rrca
	jp nc,s7
	push af
	ld a,c
	or 0x0f
	ld c,a
	pop af
s7:	ld (hl),c
	inc l
	jp nz,s3
	inc h
	dec b
	jp nz,s2
	jp _main_
	SECTION code_compiler
	PUBLIC _poll,_copy_out,_tone,_tick,_half,_two,_masks
; the counter goes up with every line of the picture, 15625 a second, round in 128: that is the clock, asked often enough
_poll:	push af
	push hl
	push de
	IFDEF TAP
	in a,(0x70)
	ENDIF
	ld a,(0x3000)
	and 0x7f
	ld hl,was
	ld e,(hl)
	ld (hl),a
	sub e
	and 0x7f
	add a,a
	ld e,a
	ld d,0
	ld hl,(rem)
	add hl,de
	ld (rem),hl
	ld de,-625		; twice 312.5 lines are a fiftieth
	add hl,de
	jp nc,p1
	ld (rem),hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
p1:	pop de
	pop hl
	pop af
	ret
_tone:	ld hl,(_half)		; about 14 ms
	ex de,hl
	ld hl,1100
t1:	ld b,d
	ld c,e
t2:	dec bc
	ld a,b
	or c
	jp nz,t2
	call _poll
	ld a,(_two)
	xor 0x80
	ld (_two),a
	ld (0x1800),a
	ld a,l
	sub e
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp nc,t1
	ret
	MACRO two
	ld a,(de)
	and c
	ld (hl),a
	inc l
	inc d
	ENDM
	MACRO next
	push hl
	ld hl,(from)
	ld e,(hl)
	inc hl
	ld (from),hl
	pop hl
	ENDM
_copy_out: ld hl,_buf
	ld (from),hl
	ld hl,0x4000
	xor a
	ld (line),a
o1:	call _poll
	push hl
	ld hl,_masks
	ld a,(line)
	add a,l
	ld l,a
	jp nc,o0
	inc h
o0:	ld c,(hl)
	pop hl
	push hl
	next			; only the right half of the first byte
	ld d,TABLE/256+2
	two
	two
	ld b,6
o2:	next
	ld d,TABLE/256
	two
	two
	two
	two
	dec b
	jp nz,o2
	next			; the left half of the last one
	ld d,TABLE/256
	two
	two
	pop de			; the same line again
	ld a,l
	add a,4
	ld l,a
	ld b,28
o3:	ld a,(de)
	ld (hl),a
	inc e
	inc l
	dec b
	jp nz,o3
	ld a,l
	add a,4
	ld l,a
	jp nc,o4
	inc h
o4:	ld a,(line)
	inc a
	ld (line),a
	cp 35		; the letters lie over the last line of blocks
	jp nz,o1
	ret
	SECTION bss_page
	PUBLIC TABLE
	ALIGN 256
TABLE:	defs 1024
	SECTION bss_compiler
_tick:	defs 2
_half:	defs 2
_two:	defs 1
_masks:	defs 36
from:	defs 2
rem:	defs 2
was:	defs 1
line:	defs 1
