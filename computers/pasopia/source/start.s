; start.s : beginning, interrupt and the copy to the screen, Toshiba Pasopia. The program is in the memory from 0000 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_old,_empty
	.area _HEADER (ABS)
	.org 0x0000
	jp begin
	.org 0x0040		; the clock chip's interrupt comes here
	.dw beat,beat,beat,beat
beat:	keepall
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
	.org 0x0100
begin:	di
	ld sp,#0x7ff0
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0f00
	ld (hl),#0
	ldir
	xor a
	ld i,a
	im 2
	call _setup
	ei
	jp _main_
	areas
_buf	= 0xa000
_old	= 0x8000		; what the screen shows
; void empty(void) : points that are off in all 16384 places of the picture memory
_empty:	xor a
	out (0x01),a
	ld de,#0xc000		; 80: points, 40: don't write yet
1$:	ld a,e
	out (0x00),a
	ld a,d
	and #0xbf
	out (0x0a),a
	ld a,d
	or #0x40
	out (0x0a),a
	inc e
	jp nz,1$
	inc d
	bit 2,d			; only the first 1024 of the 2048 places of each line are seen
	jr z,1$
	inc d
	inc d
	inc d
	inc d
	jr nz,1$
	ret
; 172 lines of 32 bytes, from line 10 of the screen on, 40 places a line, the eight lines of a sign 2048 places apart. Only what has changed goes out
_copy_out: ld bc,#_buf
	ld hl,#_old
	ld de,#0xd000+44	; 80: points, 40: don't write yet, line 2 of sign line 1, fourth place
	ld a,#172
1$:	ex af,af'
	ld a,d
	out (0x0a),a
2$:	ld a,(bc)
	cp (hl)
	jr z,3$
	ld (hl),a
	out (0x01),a
	ld a,e
	out (0x00),a
	ld a,d
	res 6,a
	out (0x0a),a		; writes
	set 6,a
	out (0x0a),a
3$:	inc c
	inc l
	inc de
	ld a,l
	and #31
	jr nz,2$
	ld a,l
	or a
	jr nz,4$
	inc b
	inc h
4$:	ld a,e
	sub #32
	ld e,a
	ld a,d
	sbc a,#0
	add a,#8
	ld d,a
	and #0x38
	jr nz,5$
	ld a,d			; next line of signs
	sub #0x40
	ld d,a
	ld a,e
	add a,#40
	ld e,a
	jr nc,5$
	inc d
5$:	ex af,af'
	dec a
	jp nz,1$
	ret
