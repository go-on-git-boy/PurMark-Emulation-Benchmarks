; start.s : beginning, interrupt and the copy to the screen, PC-88
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp,_rowfill,_wide,_bank,_clear3
	.area _HEADER (ABS)
	.org 0x4000
	di
	ld sp,#0x3f00
	ld a,#0x1b		; memory instead of the ROMs, 200 lines, fine colour picture on
	out (0x31),a
	ld hl,#0x0100		; nothing in the memory of the game
	ld de,#0x0101
	ld bc,#0x2bff
	ld (hl),#0
	ldir
	call _setup
	ld hl,#0x3f00		; the interrupts' addresses: all the same
	ld b,#8
1$:	ld (hl),#<none
	inc hl
	ld (hl),#>none
	inc hl
	djnz 1$
	ld hl,#irq
	ld (0x3f02),hl
	ld a,#0x3f
	ld i,a
	im 2
	ld a,#2			; only the one from the end of the picture
	out (0xe6),a
	ld a,#7
	out (0xe4),a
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
_buf	= 0x1000
none:	push af
	ld a,#7
	out (0xe4),a
	pop af
	ei
	ret
irq:	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	ld a,#7
	out (0xe4),a
	pop af
	ei
	ret
; void outp(u16 port, u16 v)
_outp:	ld c,l
	out (c),e
	ret
; void bank(u8 n): 0 to 2 a plane at 0xc000, 3 the memory
_bank:	add a,#0x5c
	ld c,a
	out (c),a
	ret
; void rowfill(u16 at, u16 v): 64 bytes
_rowfill: ld b,#64
1$:	ld (hl),e
	inc hl
	djnz 1$
	ret
_clear3: xor a
1$:	push af
	call _bank
	ld hl,#0xc000
	ld de,#0xc001
	ld bc,#0x3e7f
	ld (hl),#0
	ldir
	pop af
	inc a
	cp #3
	jr nz,1$
	jp _bank
; no letters over the picture
_wide:	xor a
	out (0x68),a
	out (0x51),a
	out (0x52),a
	ld a,#1
	out (0x53),a
	ret
; 172 lines from line 14 of the screen on, to the green plane, every point twice
_copy_out: ld a,#2
	call _bank
	ld de,#_buf
	ld bc,#0xc000+14*80+8
	ld a,#172
1$:	push af
	ld h,#0x0c
	.rept 32
	ld a,(de)
	inc de
	ld l,a
	ld a,(hl)
	ld (bc),a
	inc bc
	inc h
	ld a,(hl)
	ld (bc),a
	inc bc
	dec h
	.endm
	ld hl,#16
	add hl,bc
	ld b,h
	ld c,l
	pop af
	dec a
	jp nz,1$
	ld a,#3
	jp _bank
