; hot.s: Bally Astrocade: start, the two interrupts (colours, sound, clock), the player of the pictures
	.module hot
	.include "defs.inc"
	.globl _main,_tick,_strm,_bank,_play,_pal,_quiet,_ck,_sums,_sumat,_clear
	.area _HEADER (ABS)
	.org 0x2000
	jp go
	.org 0x2010
vec:	.dw line_irq,frame_irq
go:	di
	xor a,a
	out (0x0E),a
	ld sp,#0x5000
	ld hl,#0x4000
	ld de,#0x4001
	ld bc,#0x0FF0
	ld (hl),#0
	ldir
	ld a,#0x20
	ld i,a
	im 2
	ld hl,#_BLACK
	ld (_pal),hl
	ld a,#1
	ld (_quiet),a
	ld a,#200
	out (0x0A),a
	xor a,a
	out (0x08),a
	out (0x0C),a
	ld b,#8
	ld c,#0x18
1$:	out (c),a
	djnz 1$
	ld a,#0x12
	out (0x0D),a
	ld a,#245
	out (0x0F),a
	ld a,#0x08
	out (0x0E),a
	ei
	jp _main
; one picture from the stream
	.org 0x2100
; 0kkkssss: skip s, then 8-k bytes. The place in this page is where the copying begins
short:	ldi
	ldi
	ldi
	ldi
	ldi
	ldi
	ldi
	ldi
loop:	ld a,(hl)
	inc hl
	or a,a
	jp m,long
	ld c,a
	and a,#15
	add a,e
	ld e,a
	jr nc,1$
	inc d
1$:	ld a,c
	rrca
	rrca
	rrca
	and a,#14
	.db 0xDD,0x6F		; ld ixl,a
	jp (ix)
long:	ld b,#0
	cp a,#0xFE
	jr nc,ends
	ld c,a
	ld a,(hl)
	inc hl
	add a,e
	ld e,a
	jr nc,2$
	inc d
2$:	ld a,c
	res 7,c
	bit 6,c
	jr nz,fill
	cp a,#0x80
	jr z,again
	ldir
	jp loop
fill:	res 6,c
	ld a,c
	or a,a
	jr z,loop
	ld a,(hl)
	inc hl
	ld (de),a
	dec c
	push hl
	ld l,e
	ld h,d
	inc de
	ldir
	pop hl
	jp loop
; a piece that the cartridge has already
again:	ld c,(hl)		; how long
	inc hl
	ld b,(hl)		; which bank
	inc hl
	ld a,(hl)		; where
	.db 0xFD,0x6F		; ld iyl,a
	inc hl
	ld a,(hl)
	.db 0xFD,0x67		; ld iyh,a
	inc hl
	push hl
	ld l,b
	ld h,#0x3F
	ld a,(_bank)
	push af
	ld a,b
	ld (_bank),a
	ld a,(hl)
	push iy
	pop hl
	ld b,#0
	ldir
	pop af
	ld (_bank),a
	ld l,a
	ld h,#0x3F
	ld a,(hl)
	pop hl
	jp loop
ends:	jr nz,3$
	ld (_strm),hl
	pop ix
	ret
3$:	ld a,(_bank)
	inc a
	ld (_bank),a
	ld l,a
	ld h,#0x3F
	ld a,(hl)
	ld hl,#0x3000
	jp loop
_play::	push ix
	ld a,(_bank)
	ld l,a
	ld h,#0x3F
	ld a,(hl)
	ld hl,(_strm)
	ld de,#0x4000
	ld ix,#short
	jp loop
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
_tick::	.ds 2
_strm::	.ds 2
_pal::	.ds 2
_ck::	.ds 4
_sumat:: .ds 2
_bank::	.ds 1
_quiet:: .ds 1
	.area _CODE
	.macro colours
	ld b,#8
	.rept WAIT
	nop
	.endm
	outi
	outi
	outi
	outi
	outi
	outi
	outi
	outi
	.endm
; at a line of the picture: the next line, eight new colours, where left and right meet. hl' and c' belong to this alone.
; the colours change while one line of the screen is drawn
line_irq:
	ex af,af'
	exx
	ld a,(hl)
	inc hl
	out (0x0F),a
	cp a,#245
	jr z,1$
	colours
	exx
	ex af,af'
	ei
	reti
1$:	colours
	ld a,#0x12
	out (0x0D),a
	exx
	ex af,af'
	ei
	reti
; below the picture: the colours of the top, the clock, the sound
frame_irq:
	ex af,af'
	exx
	ld hl,(_pal)
	ld c,#0x0B
	ld a,(hl)		; where left and right meet
	inc hl
	out (0x09),a
	ld a,(hl)
	inc hl
	out (0x0F),a
	colours
	ld a,#0x10
	out (0x0D),a
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld a,(_quiet)
	or a,a
	jr nz,3$
	srl h
	rr l
	jr c,3$		; the sound changes 30 times a second
	ld a,h
	cp a,#>1488
	jr c,2$
	jr nz,4$
	ld a,l
	cp a,#<1488
	jr nc,4$
2$:	ld bc,#-496
	ld a,#0x80+SNDBANK-1
1$:	inc a
	add hl,bc
	jr c,1$
	ld bc,#496
	add hl,bc
	add hl,hl
	add hl,hl
	add hl,hl
	set 5,h
	set 4,h
	ld b,#0x3F
	ld c,a
	ld a,(bc)
	ld bc,#0x0818
	otir
	ld a,(_bank)
	ld l,a
	ld h,#0x3F
	ld a,(hl)
3$:	pop hl
	ld c,#0x0B
	exx
	ex af,af'
	ei
	reti
4$:	xor a,a
	out (0x16),a
	out (0x15),a
	out (0x17),a
	jr 3$
	.area _CODE
; the check number: 40 bytes of the picture as they stand in the memory now, another line every time
_sums::	push ix
	ld hl,(_sumat)
	ld de,#280
	add hl,de
	ld de,#4000
	or a,a
	sbc hl,de
	jr nc,1$
	add hl,de
1$:	ld (_sumat),hl
	ld de,#0x4000
	add hl,de
	ex de,hl
	ld hl,(_ck)
	ld bc,(_ck+2)
	.db 0xDD,0x2E,40	; ld ixl,40
2$:	ld a,(de)
	inc de
	add hl,hl
	jr nc,3$
	inc l
3$:	add a,l
	ld l,a
	jr nc,4$
	inc h
4$:	push hl
	add hl,bc
	ld b,h
	ld c,l
	pop hl
	.db 0xDD,0x2D		; dec ixl
	jr nz,2$
	ld (_ck),hl
	ld (_ck+2),bc
	pop ix
	ret
_clear:: ld hl,#0x4000
	ld de,#0x4001
	ld bc,#3999
	ld (hl),#0
	ldir
	ret
