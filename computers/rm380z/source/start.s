; start.s : beginning, clock, tone and the copy to the screen, Research Machines 380Z with the high resolution board. The program is in the memory from 0100 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_poll,_tone,_half,_old,_which,_wide,_wipe
	.area _HEADER (ABS)
	.org 0x0100
	di
	ld sp,#0x7ff0
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0f00
	ld (hl),#0
	ldir
	call _setup
	jp _main_
	areas
	.area _DATA
was:	.ds 1
_half:	.ds 2
	.area _CODE
_buf	= 0xa000
_old	= 0x8000		; what the screen shows
_wide	= 0x9800		; the left four points of a byte in two bits each, then the right four
_which	= 0x9a00		; the colour of each line, four times
; the computer has no clock for programs, but it can see when the television goes back to the top: 50 times a second for 4.6 ms. Each time plays the tune
_poll:	push af
	ld a,(0xfbfe)
	and #0x40
	jr nz,1$
	ld (was),a
	pop af
	ret
1$:	ld a,(was)
	or a
	jr nz,2$
	inc a
	ld (was),a
	push hl
	push de
	push bc
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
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
	pop de
	pop hl
2$:	pop af
	ret
; about 15 ms of the note, half a wave in steps of 26 clocks
_tone:	ld bc,#1900
1$:	call _poll
	ld hl,(_half)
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
	or #2			; 80: no letters over the picture, 40: loudspeaker
	rrca
	rrca
	ld (0xfbfd),a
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
; void wipe(u8* p, u8 pages) : zeros, 256 at a time
_wipe:	pop bc
	pop de
	push de
	push bc
	ld a,e
	pop bc
	inc sp
	push bc
1$:	push af
	ld d,h
	ld e,l
	inc de
	ld bc,#255
	ld (hl),#0
	ldir
	inc hl
	call _poll
	pop af
	dec a
	jr nz,1$
	ret
; 32 bytes a line, 172 lines, from line 10 of 192 on. The screen memory is seen from F000 on, 16 lines a time; the bytes of a column follow each other. Only what has changed goes there
_copy_out: ld bc,#_buf
	ld hl,#_old
	ld a,#10
cl1:	call _poll
	push af
	rrca
	rrca
	rrca
	rrca
	and #15
	ld (0xfb01),a
	ld d,#>_which
	pop af
	push af
	ld e,a
	ld a,(de)
	ld (k1+1),a
	ld (k2+1),a
	pop af
	push af
	and #15
	or #0x80
	ld e,a
	ld d,#0xf0
cl2:	ld a,(bc)
	cp (hl)
	jr nz,ch5
	ld a,e
	add a,#32
	ld e,a
	jr c,cc1
ch3:	inc bc
	inc hl
	ld a,l
	and #31
	jp nz,cl2
	pop af
	inc a
	cp #182
	jp nz,cl1
	ret
cc1:	inc d
	jp ch3
ch5:	ld (hl),a
	push hl
	ld l,a
	ld h,#>_wide
	ld a,(hl)
k1:	and #0
	ld (de),a
	ld a,e
	add a,#16
	ld e,a
	jr nc,1$
	inc d
1$:	inc h
	ld a,(hl)
k2:	and #0
	ld (de),a
	pop hl
	ld a,e
	add a,#16
	ld e,a
	jr c,cc1
	jp ch3
