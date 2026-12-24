; start.s : beginning, clock and the copy to the screen, Sharp MZ-80K
	.module start
	.include "size.inc"
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_poll
	.area _HEADER (ABS)
	.org 0x1200
	di
	ld sp,#0xd000
	ld hl,#0x6000		; nothing in the memory of the game
	ld de,#0x6001
	ld bc,#0x1fff
	ld (hl),#0
	ldir
	ld hl,#0xe007		; second counter of the clock chip: 31250 a second, once round in 65536
	ld (hl),#0x74
	ld l,#5
	ld (hl),#0
	ld (hl),#0
	call _setup
	jp _main_
	areas
	.area _DATA
base:	.ds 2
	.area _CODE
_buf	= 0x6800
; the game asks the counter often enough, that is the clock: fifty steps a second, each one plays the tune
_poll:	push af
	push hl
	push de
0$:	ld a,#0x40
	ld (0xe007),a
	ld a,(0xe005)
	ld e,a
	ld a,(0xe005)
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
	add a,#<signs
	ld e,a
	ld a,(de)
	ld (hl),a
	inc hl
	.endm
_copy_out: push ix
	ld ix,#_buf
	ld hl,#0xd000
	ld d,#>signs
	ld a,#24
2$:	call _poll
	push af
	ld a,#STRIDE
1$:	push af
	ld b,0(ix)
	ld c,STRIDE(ix)
	inc ix
	cell
	cell
	cell
	cell
	pop af
	dec a
	jp nz,1$
	ld bc,#STRIDE
	add ix,bc
	pop af
	dec a
	jp nz,2$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x1270
signs:	; upper left 1, upper right 2, lower left 4, lower right 8
	.db 0xf0,0xf8,0xf4,0xfc,0xf2,0xfa,0xf6,0xfe,0xf1,0xf9,0xf5,0xfd,0xf3,0xfb,0xf7,0xff
	.area _CODE
