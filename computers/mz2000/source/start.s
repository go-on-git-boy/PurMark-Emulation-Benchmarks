; start.s : beginning, clock, tone and the copy to the screen, Sharp MZ-2000 and MZ-80B. The program is in the memory from 0000 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp,_poll,_tone,_half,_old,_fill,_older
	.area _HEADER (ABS)
	.org 0x0000
	di
	ld sp,#0x7ff0
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0f00
	ld (hl),#0
	ldir
	ld a,#0x0f		; the lines that choose the screen memory are outputs
	out (0xe9),a
	xor a
	out (0xe8),a
	ld a,#0x34		; first counter of the clock chip: 31250 a second, once round in 65536
	out (0xe7),a
	xor a
	out (0xe4),a
	out (0xe4),a
	call _setup
	jp _main_
	areas
	.area _DATA
base:	.ds 2
_half:	.ds 2
_older:	.ds 1
	.area _CODE
_buf	= 0xa000
_old	= 0x8000		; what the screen shows
; void outp(u8 port, u8 v)
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
; void fill(u8 lines, u8 v) : screen memory from C000 on, 256 bytes a time
_fill:	ld b,a
	ld a,l
	ld hl,#0xc000
	ld c,#0
1$:	ld (hl),a
	inc l
	ld (hl),a
	inc l
	jp nz,1$
	inc h
	call _poll
	djnz 1$
	ret
; the game asks the counter often enough, that is the clock: fifty steps a second, each one plays the tune
_poll:	push af
	push hl
	push de
0$:	xor a
	out (0xe7),a
	in a,(0xe4)
	ld e,a
	in a,(0xe4)
	ld d,a
	ld hl,(base)		; it counts down
	or a
	sbc hl,de
	ld de,#625
	or a
	sbc hl,de
	jr c,9$
	ld hl,(base)
	or a
	sbc hl,de
	ld (base),hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	push bc
	keepall
	exx
	push bc
	push de
	push hl
	call _music
	pop hl
	pop de
	pop bc
	exx
	backall
	pop bc
	jr 0$
9$:	pop de
	pop hl
	pop af
	ret
; about 12 ms of the note, half a wave in steps of 26 clocks
_tone:	ld bc,#1900
1$:	ld hl,(_half)
	ld a,h
	or l
	ret z
2$:	dec hl
	ld a,h
	or l
	nop
	jr nz,2$
	ld a,(level)
	xor #1
	ld (level),a
	or #4			; line 2 of port C
	out (0xe3),a
	ld hl,(_half)
	ld a,c
	sub l
	ld c,a
	ld a,b
	sbc a,h
	ld b,a
	jr nc,1$
	ret
	.area _DATA
level:	.ds 1
	.area _CODE
; 32 bytes a line, 172 lines. Only what has changed goes to the screen, because the screen memory makes the processor wait. MZ-2000: every point twice, 80 bytes a line
_copy_out: ld a,(_older)
	or a
	jr nz,older
	ld bc,#_buf
	ld hl,#_old
	ld de,#0xc000+14*80+8
	ld a,#172
1$:	ex af,af'
	and #7
	call z,_poll
2$:	ld a,(bc)
	cp (hl)
	jp z,3$
	ld (hl),a
	push hl
	ld h,#0x96
	ld l,a
	ld a,(hl)
	ld (de),a
	inc h
	inc de
	ld a,(hl)
	ld (de),a
	dec de
	pop hl
3$:	inc bc
	inc hl
	inc de
	inc de
	ld a,l
	and #31
	jp nz,2$
	ld a,e
	add a,#16
	ld e,a
	jr nc,4$
	inc d
4$:	ex af,af'
	dec a
	jp nz,1$
	ret
; MZ-80B: 40 bytes a line
older:	ld bc,#_buf
	ld hl,#_old
	ld de,#0xe000+14*40+4
	ld a,#172
1$:	ex af,af'
	and #7
	call z,_poll
2$:	ld a,(bc)
	cp (hl)
	jp z,3$
	ld (hl),a
	push hl
	ld h,#0x98
	ld l,a
	ld a,(hl)
	ld (de),a
	pop hl
3$:	inc bc
	inc hl
	inc de
	ld a,l
	and #31
	jp nz,2$
	ld a,e
	add a,#8
	ld e,a
	jr nc,4$
	inc d
4$:	ex af,af'
	dec a
	jp nz,1$
	ret
