; start.s : beginning, clock and the copy to the screen, NewBrain
	.module start
	.globl _main_,_buf,_copy_out,_tick,_poll,_setup
	.area _HEADER (ABS)
	.org 0x0f00
	di
	ld sp,#0x7000
	ld hl,#0x4800		; nothing in the memory of the game
	ld de,#0x4801
	ld bc,#0x07ff
	ld (hl),#0
	ldir
	call _setup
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
; the signal of the clock, 50 times a second, stays until it is taken back with port 4. No interrupt is used
_poll:	push af
	in a,(0x14)
	and #0x20
	jr nz,1$
	in a,(4)
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
1$:	pop af
	ret
	.macro cell
	xor a
	rl c
	rla
	rl c
	rla
	rl b
	rla
	rl b
	rla
	exx
	ld l,a
	ld a,(hl)
	ld (de),a
	inc de
	exx
	.endm

; two lines of blocks make a line of letters
_copy_out: push ix
	ld ix,#_buf
	exx
	ld h,#>signs
	ld de,#0x7002
	exx
	ld e,#23
1$:	call _poll
	ld d,#10
2$:	ld c,0(ix)
	ld b,10(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec d
	jp nz,2$
	ld bc,#10
	add ix,bc
	exx
	ld a,e
	add a,#24
	ld e,a
	jr nc,3$
	inc d
3$:	exx
	dec e
	jp nz,1$
	pop ix
	ret
	.area _SIGNS (ABS)
	.org 0x1000
signs:	.db 32,46,44,95,39,93,47,74,39,92,91,76,34,55,70,35	; left upper 8, right upper 4, left lower 2, right lower 1
