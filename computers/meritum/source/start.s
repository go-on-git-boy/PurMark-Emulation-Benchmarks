; start.s : beginning, clock, sound and the copy to the screen, Meritum I Model 2
	.module start
	.include "size.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_bp,_poll
	.area _HEADER (ABS)
	.org 0x5200
	di
	ld sp,#0xfff0
	ld hl,#0xc000		; nothing in the memory of the game
	ld de,#0xc001
	ld bc,#0x2fff
	ld (hl),#0
	ldir
	ld a,#0x74		; second counter of the clock chip: once round in 65536 millionths of a second
	out (0xfb),a
	xor a
	out (0xf9),a
	out (0xf9),a
	call _setup
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
base:	.ds 2
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0xd400
; the game asks the counter often enough, that is the clock: a hundred steps a second. Every second one plays the tune
_poll:	push af
	push hl
	push de
0$:	ld a,#0x40
	out (0xfb),a
	in a,(0xf9)
	ld e,a
	in a,(0xf9)
	ld d,a
	ld hl,(base)		; it counts down
	or a
	sbc hl,de
	ld de,#10000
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
	bit 0,l
	jr z,0$
	push bc
	push ix
	push iy
	ex af,af'
	exx
	push af
	push bc
	push de
	push hl
	call _music
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld c,#1
	ld hl,#250		; so long, whatever the note
1$:	ld b,e
2$:	djnz 2$
	ld a,c
	xor #3
	ld c,a
	out (0xff),a
	ld d,#0
	or a
	sbc hl,de
	jr nc,1$
	xor a
	out (0xff),a
3$:	pop hl
	pop de
	pop bc
	pop af
	exx
	ex af,af'
	pop iy
	pop ix
	pop bc
	jr 0$
9$:	pop de
	pop hl
	pop af
	ret
	.macro cell
	xor a
	rlc b
	rla
	rlc b
	rla
	rlc c
	rla
	rlc c
	rla
	rlc d
	rla
	rlc d
	rla
	ld l,a
	ld a,(hl)
	exx
	ld (hl),a
	inc hl
	exx
	.endm
; three lines of blocks make a line of signs
_copy_out: push ix
	ld ix,#_buf
	ld h,#>signs
	exx
	ld hl,#0x3c00
	ld b,#15
	exx
2$:	call _poll
	ld e,#16
1$:	ld b,0(ix)
	ld c,STRIDE(ix)
	ld d,STRIDE*2(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec e
	jp nz,1$
	ld de,#STRIDE*2
	add ix,de
	exx
	dec b
	exx
	jp nz,2$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0xbf00
signs:
	.db 128,160,144,176,136,168,152,184,132,164,148,180,140,172,156,188
	.db 130,162,146,178,138,170,154,186,134,166,150,182,142,174,158,190
	.db 129,161,145,177,137,169,153,185,133,165,149,181,141,173,157,189
	.db 131,163,147,179,139,171,155,187,135,167,151,183,143,175,159,191
