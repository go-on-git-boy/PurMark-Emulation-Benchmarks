; start.s : beginning, interrupt, sound and the copy to the screen, TRS-80 Model I, III and 4
	.module start
	.include "size.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_bp
	.area _HEADER (ABS)
	.org 0x5200
	di
	ld sp,#0xfff0
	ld hl,#0xc000		; nothing in the memory of the game
	ld de,#0xc001
	ld bc,#0x2fff
	ld (hl),#0
	ldir
	ld a,#0xc3		; both models go on at 4012 when the clock interrupts
	ld (0x4012),a
	ld hl,#irq
	ld (0x4013),hl
	im 1
	ld a,(0x0125)		; Model III and 4 have an I here
	cp #0x49
	ld a,#3
	jr nz,1$
	ld a,#4			; only the clock may interrupt
	out (0xe0),a
	ld a,#0x28		; screen of 64 letters, the port at EC as the maker sets it
	out (0xec),a
	ld a,#4
1$:	ld (more),a
	call _setup
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
more:	.ds 1
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
_buf	= 0xd400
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
	ld a,(0x37e0)		; the request is served: Model I
	in a,(0xec)		; and Model III
	ld a,(more)
	ld b,a
4$:	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	bit 0,l
	jr z,5$
	push bc
	call _music
	pop bc
5$:	djnz 4$
	ld a,(_bp)
	or a
	jr z,3$
	ld e,a
	ld c,#1
	ld hl,#500		; so long, whatever the note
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
	pop hl
	pop de
	pop bc
	pop af
	ei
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
2$:	ld e,#16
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
