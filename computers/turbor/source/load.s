; load.s : beginning of the cartridge (64 KB in pieces of 8 KB, ASCII8): copies everything into the memory of the turbo R and changes to its fast processor
	.module load
	.area _HEADER (ABS)
	.org 0x4000
	.db 0x41,0x42
	.dw begin
	.dw 0,0,0,0,0,0
begin:	ld a,(0x002D)		; 3: turbo R. Anything else goes on without the game
	cp #3
	ret c
	di
	ld sp,#0xF300
	ld a,#0x81		; processor R800
	call 0x0180
	di
	ld hl,#0xFFFF		; the finer choice reads inverted: that of page 3 for all pages
	ld a,(hl)
	cpl
	call all
	ld (hl),a
	in a,(0xA8)
	ld b,a
	call all
	ld d,a			; for later: all pages memory
	and #3
	ld c,a
	ld a,b
	and #0xFC
	or c
	out (0xA8),a		; now page 0 only
	push de
	ld a,#11		; pieces 1 and 2 into memory 11, 3 and 4 into 12
	out (0xFC),a
	ld a,#1
	ld de,#0
	call piece
	call piece
	ld b,a
	ld a,#12
	out (0xFC),a
	ld a,b
	ld de,#0
	call piece
	call piece
	ld de,#0xC800		; 5 and 6: C800 to EFFF
	call piece
	ld (0x6800),a
	ld hl,#0x6000
	ld bc,#0x0800
	ldir
	ld hl,#last
	ld de,#0xF200
	ld bc,#lastend-last
	ldir
	pop de
	jp 0xF200
last:	ld a,#11
	out (0xFD),a
	inc a
	out (0xFE),a
	ld a,d
	out (0xA8),a
	jp 0x4000
lastend:
piece:	ld (0x6800),a
	ld hl,#0x6000
	ld bc,#0x2000
	ldir
	inc a
	ret
; the upper two bits four times
all:	rlca
	rlca
	and #3
	ld e,a
	add a,a
	add a,a
	or e
	ld e,a
	rlca
	rlca
	rlca
	rlca
	or e
	ret
	.area _DATA
