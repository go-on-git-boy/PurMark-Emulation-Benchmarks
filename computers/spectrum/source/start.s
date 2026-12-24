; start.s : beginning, interrupt, loudspeaker and the copy to the screen, ZX Spectrum
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_bp
	.area _HEADER (ABS)
	.org 0x6000
	di
	ld sp,#0xfdf0
	xor a
	out (0xfe),a
	ld hl,#0xd600		; nothing in the memory of the game
	ld de,#0xd601
	ld bc,#0x09ff
	ld (hl),a
	ldir
	ld hl,#0xfe00
	ld de,#0xfe01
	ld bc,#256
	ld (hl),#0xfd
	ldir
	ld a,#0xc3
	ld (0xfdfd),a
	ld hl,#irq
	ld (0xfdfe),hl
	ld a,#0xfe
	ld i,a
	im 2
	call _setup
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0xe000
irq:	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ex af,af'
	exx
	push af
	push bc
	push de
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld c,#0
	ld hl,#400		; so long, whatever the note
1$:	ld b,e
2$:	djnz 2$
	ld a,c
	xor #0x10
	ld c,a
	out (0xfe),a
	ld d,#0
	or a
	sbc hl,de
	jr nc,1$
	xor a
	out (0xfe),a
3$:	pop hl
	pop de
	pop bc
	pop af
	exx
	ex af,af'
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	reti
; void ay(u8 r, u8 v): a, l
_ay:	ld bc,#0xfffd
	out (c),a
	ld b,#0xbf
	out (c),l
	ret
; 172 lines, from line 8 of the screen on
_copy_out: ld hl,#_buf
	ld a,#8
1$:	push af
	ld b,a			; the address of a line: 010 y7 y6 y2 y1 y0, y5 y4 y3 00000
	and #7
	ld d,a
	ld a,b
	rrca
	rrca
	rrca
	and #0x18
	or d
	or #0x40
	ld d,a
	ld a,b
	add a,a
	add a,a
	and #0xe0
	ld e,a
	.rept 32
	ldi
	.endm
	pop af
	inc a
	cp #180
	jp nz,1$
	ret
