; start.s : head of the cartridge, beginning, interrupt and the copy to the screen, Timex Sinclair 2068
	.module start
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_ay,_lines
	.area _HEADER (ABS)
	.org 0x8000
	.db 2,2			; machine program, cartridge for 8000 and up
	.dw begin
	.db 0x8f		; it uses the pieces 8000, A000 and C000
	.db 1			; starts by itself
	.dw 0
begin:	di
	ld a,#0x70		; the same pieces, also where nothing has switched them on
	out (0xf4),a
	ld a,#2			; screen with two colours for every eight points
	out (0xff),a
	ld sp,#0x7ffe
	xor a
	out (0xfe),a
	ld hl,#0xf580		; nothing in the memory of the game
	ld de,#0xf581
	ld bc,#0x0a7e
	ld (hl),a
	ldir
	ld hl,#0x7b00		; the table of the interrupt
	ld de,#0x7b01
	ld bc,#256
	ld (hl),#0x7d
	ldir
	ld a,#0xc3
	ld (0x7d7d),a
	ld hl,#irq
	ld (0x7d7e),hl
	ld a,#0x7b
	ld i,a
	im 2
	call _setup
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
_buf	= 0xe000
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
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
pop hl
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
	reti
; void ay(u8 r, u8 v): a, l
_ay:	out (0xf5),a
	ld a,l
	out (0xf6),a
	ret
; void lines(const u8* colours): how many lines and their colour, from line 8 on, up to a nought
_lines:	ex de,hl
	ld c,#8
1$:	ld a,(de)
	or a
	ret z
	ld b,a
	inc de
2$:	ld a,c
	and #7
	ld h,a
	ld a,c
	rrca
	rrca
	rrca
	and #0x18
	or h
	or #0x60
	ld h,a
	ld a,c
	add a,a
	add a,a
	and #0xe0
	ld l,a
	push bc
	ld b,#32
	ld a,(de)
3$:	ld (hl),a
	inc hl
	djnz 3$
	pop bc
	inc c
	djnz 2$
	inc de
	jr 1$
; 172 lines, from line 8 of the screen on
_copy_out: ld hl,#_buf
	ld a,#8
1$:	push af
	ld b,a			; the address of a line: 010 y7 y6 y2 y1 y0, y5 y4 y3 00000
	and #7
	ld d,a
	ld a,b
	rrca
	rrca
	rrca
	and #0x18
	or d
	or #0x40
	ld d,a
	ld a,b
	add a,a
	add a,a
	and #0xe0
	ld e,a
	.rept 32
	ldi
	.endm
	pop af
	inc a
	cp #180
	jp nz,1$
	ret
