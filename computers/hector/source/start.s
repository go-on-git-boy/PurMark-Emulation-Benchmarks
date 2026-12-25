; start.s : beginning, interrupt, tone and the copy to the screen, Hector. The program is in the memory from 4000 on, the screen from C000 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_tone,_half,_two,_lines
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0xbffe
	xor a
	ld (0x0800),a		; screen memory on, full speed
	ld hl,#0xa400		; nothing in the memory of the game
	ld de,#0xa401
	ld bc,#0x1a00
	ld (hl),a
	ldir
	ld hl,#0xc000		; nor on the screen
	ld de,#0xc001
	ld bc,#0x3aff
	ld (hl),a
	ldir
	ld hl,#0xfe00		; table of the interrupt, whatever number comes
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
irq:	keepall
	exx
	push bc
	push de
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop hl
	pop de
	pop bc
	exx
	backall
	ei
	reti
	areas
_buf	= 0xa800
_lines	= 0xfd00		; for each line: which points of a pair, 55, AA or FF
	.area _DATA
_half:	.ds 2
_two:	.ds 1			; two of the colours; bit 7 is the loudspeaker
	.area _CODE
; about 12 ms of the note, half a wave in steps of 26 clocks
_tone:	ld bc,#2300
1$:	ld hl,(_half)
	ld a,h
	or l
	ret z
2$:	dec hl
	ld a,h
	or l
	nop
	jr nz,2$
	ld a,(_two)
	xor #0x80
	ld (_two),a
	ld (0x1800),a
	ld hl,(_half)
	ld a,c
	sub l
	ld c,a
	ld a,b
	sbc a,h
	ld b,a
	jr nc,1$
	ret
; 28 bytes a line, 172 lines, from line 28 of the screen on. Each byte becomes two through the tables at FB00 and FC00
_copy_out: push ix
	ld hl,#_buf
	ld de,#0xc000+28*64+2
	ld b,#0xfb
	.db 0xdd,0x2e,0	; ld ixl,0
1$:	push hl
	ld h,#0xfd
	.db 0xdd,0x7d	; ld a,ixl
	ld l,a
	ld a,(hl)
	.db 0xdd,0x67	; ld ixh,a
	pop hl
	.rept 28
	ld c,(hl)
	ld a,(bc)
	.db 0xdd,0xa4	; and ixh
	ld (de),a
	inc e
	inc b
	ld a,(bc)
	.db 0xdd,0xa4	; and ixh
	ld (de),a
	inc e
	dec b
	inc hl
	.endm
	ld a,e
	add a,#8
	ld e,a
	jr nc,2$
	inc d
2$:	.db 0xdd,0x2c	; inc ixl
	.db 0xdd,0x7d	; ld a,ixl
	cp #172
	jp nz,1$
	pop ix
	ret
