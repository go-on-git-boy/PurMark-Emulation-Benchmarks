; start.s : beginning, clock and the copy to the picture chip, Philips VG 5000
	.module start
	.globl _main_,_buf,_copy_out,_tick,_setup
	.area _HEADER (ABS)
	.org 0x4c00
	di
	ld sp,#0x4bf0
	ld hl,#0x7a00		; nothing in the memory of the game
	ld de,#0x7a01
	ld bc,#0x05ff
	ld (hl),#0
	ldir
	ld hl,#0x4a00		; the interrupts go to 4949 whatever the computer puts on its lines
	ld de,#0x4a01
	ld bc,#0x0100
	ld (hl),#0x49
	ldir
	ld a,#0xc3
	ld (0x4949),a
	ld hl,#beat
	ld (0x494a),hl
	ld a,#0x4a
	ld i,a
	im 2
	call _setup
	ei
	jp _main_
beat:	push af
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld a,#40		; the signal stays for a tenth of a millisecond, it must not count twice
1$:	dec a
	jr nz,1$
	pop hl
	pop af
	ei
	ret
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
	.macro cell		; a sign: 64 and three pairs of blocks
	ld a,#1
	rl b
	rla
	rl b
	rla
	rl c
	rla
	rl c
	rla
	rl d
	rla
	rl d
	rla
	out (0xcf),a
	.endm
	.macro reg n,v		; register n of the picture chip
	ld a,#n
	out (0x8f),a
	ld a,v
	out (0xcf),a
	.endm
; 23 lines of 39 signs of our own. The chip puts each one into its memory by itself (command 31) and goes on to the next place
_copy_out: push ix
	ld ix,#_buf
	reg 0,#0x31
	ld l,#8
1$:	reg 6,l
	reg 7,#0
	ld a,#9			; register 1, and start the command with every value
	out (0x8f),a
	ld h,#9
2$:	ld b,0(ix)
	ld c,10(ix)
	ld d,20(ix)
	inc ix
	cell
	cell
	cell
	cell
	dec h
	jp nz,2$
	ld b,0(ix)
	ld c,10(ix)
	ld d,20(ix)
	cell
	cell
	cell
	ld bc,#21
	add ix,bc
	inc l
	ld a,l
	cp #31
	jp nz,1$
	pop ix
	ret
