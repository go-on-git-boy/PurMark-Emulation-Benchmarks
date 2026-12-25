;sound.s, made by driver.py
	.module sound
	.area _HEADER (ABS)
	.org 0
	di
	ld sp,#0x1FF0
	im 1
	jp idle
	.org 0x38
	push af ; a new picture: count its groups of 11 numbers. The interrupt stays off (it is asked for during a whole line) until the 9th number of the group allows it again
	ld a,#32
	ld (0x1F04),a
	pop af
	reti
; ---- quiet, until the game says where to play
idle:	di
	ld hl,#0x4000
	ld (hl),#0x2B
	nop
	nop
	inc l
	ld (hl),#0x80
	dec l
	ld b,#6
	ld de,#silent
1$:	ld (hl),#0x28
	ld a,(de)
	inc de
	inc l
	push af
	pop af
	ld (hl),a
	dec l
	push af
	pop af
	djnz 1$
	ld a,#0x9F
	ld (0x7F11),a
	ld a,#0xBF
	ld (0x7F11),a
	ld a,#0xDF
	ld (0x7F11),a
	ld a,#0xFF
	ld (0x7F11),a
	ld a,#0x2A
	ld (0x4000),a
2$:	ld a,(0x1F00)
	or a
	jr z,2$
start:	di
	ld a,(0x1F00)
	ld b,a
	xor a
	ld (0x1F00),a
	ld a,b
	cp #2
	jr z,idle
	exx
	call bank
	ld de,#0x1D00
	ld bc,#224
	ldir
	ld bc,#0x7FFF
	exx
	ld hl,#0x1D00
	ld d,#0
	xor a
	ld (0x1F04),a
	ld a,#0x2A
	ld (0x4000),a
	ei
	jp none
silent:	.db 0,1,2,4,5,6
bank:	push af
	ld hl,(0x1F01)
	inc hl
	ld (0x1F01),hl
	dec hl
	ld a,l
	ld b,h
	ld hl,#0x6000
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),a
	rrca
	ld (hl),b
	ld h,#0x80
	pop af
	ret
none:
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld a,(0x1F00)
	or a
	jp nz,start
	ld b,#7
	djnz .
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	ld b,#9
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	di
	ld a,(0x1F04)
	dec a
	ld (0x1F04),a
	ei
	sub #3
	cp #25
	sbc a,a
	ld d,a
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ld a,e
	exx
	sub l
	cp #210
	sbc a,a
	and d
	ld d,a
	ld b,#6
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	bit 0,d
	ld b,#7
	djnz .
	ld a,#0
	nop
	nop
	nop
	nop
	nop
	nop
	jp nz,more
	jp none
more:
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ld a,h
	or a
	call z,bank
	ldi
	ldi
	ldi
	ldi
	ldi
	ld bc,#0x7FFF
	exx
	ld a,#0
	ld a,#0
	ld a,#0
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld a,(0x1F00)
	or a
	jp nz,start
	ld b,#2
	djnz .
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	ld b,#4
	djnz .
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	exx
	di
	ld a,(0x1F04)
	dec a
	ld (0x1F04),a
	ei
	sub #3
	cp #25
	sbc a,a
	ld d,a
	ld a,#0
	nop
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	exx
	ldi
	ldi
	ldi
	ld d,#0x1D
	exx
	exx
	ld a,e
	exx
	sub l
	cp #210
	sbc a,a
	and d
	ld d,a
	ld a,#0
	ld a,#0
	ld a,#0
	nop
	nop
	nop
	nop
	nop
	nop
	ld a,(hl)
	inc l
	ld (0x4001),a
	bit 0,d
	ld b,#7
	djnz .
	ld a,#0
	nop
	nop
	nop
	nop
	nop
	nop
	jp nz,more
	jp none
