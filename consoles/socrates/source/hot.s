; hot.s : what runs in the console's memory (B200 on): the player of the pictures, the clock with the sound, the sums
	.module hot
CUR	= 0xba00	; which 16 KB of the cartridge is seen at 4000
TICK	= 0xba02
SHOWN	= 0xba04
MUS	= 0xba06
BK	= 0xba08	; where the pictures go on: 16 KB, place
PTR	= 0xba0a
PAGE	= 0xba0c	; 0 or 8: the picture that is drawn on
CK	= 0xba10	; the number, 4 bytes
ROW	= 0xba14
SV	= 0xba16
MUSBANK	= 0x11
	.area _HEADER (ABS)
	.org 0xb200
	jp play
	jp wipe
	jp sums
	jp pal
	jp wipeall
; next picture into the hidden half of the memory
play:	ld a,(BK)
	ld (CUR),a
	out (0),a
	ld hl,(PTR)
	ld a,(PAGE)
	or #1
	out (8),a
	ld de,#0xc000
	call next
	ld a,(PAGE)
	or #5
	out (8),a
	ld de,#0xc000
	call next
	ld (PTR),hl
	ld a,(CUR)
	ld (BK),a
home:	ld a,#0x10
	ld (CUR),a
	out (0),a
	ret
more:	ld a,(CUR)		; the next 16 KB of the cartridge
	inc a
	bit 4,a
	jr nz,1$
	add a,#16
1$:	ld (CUR),a
	out (0),a
	ld hl,#0x4000
	jp next
	.org 0xb300		; one step: by the three highest bits of its first byte
slots:	ld a,c			; 0: a long piece, a fill or the end
	add a,e
	ld e,a
	jr nc,1$
	inc d
1$:	ld a,(hl)
	inc hl
	ld (2$+1),a
2$:	jp long
	.macro slot n ?m
	.org 0xb300+n*32
	ld a,c
	and #31
	add a,e
	ld e,a
	jr nc,m
	inc d
m:	.rept n
	ldi
	.endm
	jp next
	.endm
	slot 1
	slot 2
	slot 3
	slot 4
	slot 5
	slot 6
	.org 0xb3e0		; 7: skip of a whole byte, up to 24 bytes
	ld a,(hl)
	inc hl
	add a,e
	ld e,a
	jr nc,3$
	inc d
3$:	ld a,c
	and #31
	add a,a
	ld (4$+1),a
4$:	jp mid
	.org 0xb400
long:	.rept 120
	ldi
	.endm
	jp next
	jp fill			; 243
	jp next
	ret			; 249: the end of this half
	nop
	nop
	jp more			; 252
	.org 0xb500
fills:	.rept 120
	ld (de),a
	inc e
	.endm
next:	ld a,(hl)
	inc hl
	ld c,a
	and #0xe0
	ld (5$+1),a
5$:	jp slots
	.org 0xb600		; the table for the interrupt: 257 bytes b8
	.rept 257
	.db 0xb8
	.endm
fill:	ld b,(hl)
	inc hl
	ld a,(hl)
	inc hl
	ld (6$+1),a
	ld a,b
6$:	jp fills
; the 8 own colours of 200 lines, hl: 1600 bytes
pal:	ld a,#0x0d
	out (8),a
	ld de,#0xf80a
	ld a,#8
1$:	ld bc,#200
	ldir
	ex de,hl
	ld bc,#56
	add hl,bc
	ex de,hl
	dec a
	jr nz,1$
	ret
; the sum of two lines of the picture that was drawn last: line ROW, of 100 pairs
sums:	ld a,(ROW)
	inc a
	cp #100
	jr c,1$
	xor a
1$:	ld (ROW),a
	add a,#5		; the picture begins in line 10
	ld h,a			; pair * 256
	ld l,#6
	ld a,(PAGE)
	or #1
	bit 6,h
	jr z,2$
	or #4
2$:	out (8),a
	ld a,h
	or #0xc0
	ld h,a
	xor a			; every byte: turn by one bit, then exclusive or
	ld c,a
	ld d,#2
3$:	ld e,#12
4$:	.rept 10
	rlca
	xor (hl)
	inc l
	.endm
	dec e
	jp nz,4$
	ld b,c
	ld c,a
	ld a,l
	add a,#8
	ld l,a
	ld a,c
	dec d
	jp nz,3$
	jp tail
	.org 0xb8b8
clock:	push af
	push bc
	push hl
	ld a,(SHOWN)
	out (0x21),a
	ld hl,(TICK)
	inc hl
	ld (TICK),hl
	ld a,#MUSBANK
	out (0),a
	ld hl,(MUS)
	ld c,#0x10
	outi
	inc c
	outi
	inc c
	outi
	inc c
	outi
	ld a,h
	cp #0x7f		; silence from there on
	jr nc,1$
	ld (MUS),hl
1$:	ld a,(CUR)
	out (0),a
	pop hl
	pop bc
	pop af
	ei
	ret
	.org 0xb900
mid:	.rept 24
	ldi
	.endm
	jp next
tail:	ld hl,(CK)		; number = number * 2 (round) + the sums
	add hl,hl
	ld de,(CK+2)
	ex de,hl
	adc hl,hl
	ex de,hl
	jr nc,1$
	inc hl
1$:	add hl,bc
	ld (CK),hl
	jr nc,2$
	inc de
2$:	ld (CK+2),de
	ret
; all black: the whole memory of a picture, or its 200 lines
wipeall: ld bc,#0x00c8
	ld hl,#0xf200
	jr black
wipe:	ld bc,#0xeca4
	ld hl,#0xe900
black:	ld (SV),sp
	ld a,(PAGE)
	or #5
	out (8),a
	ld de,#0
	ld sp,hl
1$:	.rept 32
	push de
	.endm
	dec c
	jp nz,1$
	ld a,(PAGE)
	or #1
	out (8),a
	ld sp,#0
2$:	.rept 32
	push de
	.endm
	dec b
	jp nz,2$
	ld sp,(SV)
	ret
tend:
