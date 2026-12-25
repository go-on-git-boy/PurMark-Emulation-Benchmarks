; start.s : beginning, interrupt and the copy to the screen, Tiki 100. The program is in the memory from 0100 on. The screen memory covers half of the memory while it is seen, so everything that is needed then lies above C000
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_old,_copy_out,_wipe,_outp,_bands,_which,_find
SYL	= 0x1c			; drives, memory: bit 2 the start program is off, bit 3 the screen memory is seen
OFF	= 0x44
SEE	= 0x4c
_old	= 0xc000		; what the screen shows, 172 lines of 32 bytes
_buf	= 0xd600
_bands	= 0xec00		; for each kind of line 16 times two bytes: four points
_which	= 0xed00		; the kind of each line, times 32
	.area _HEADER (ABS)
	.org 0x0100
	jp begin
from:	.dw 0			; pack.py writes the place of the upper part here, and its length
len:	.dw 0
begin:	di
	ld sp,#0xfff0
	ld hl,(from)
	ld de,#0xee00
	ld bc,(len)
	ldir
	ld hl,#0x7000		; nothing in the memory of the game
	ld de,#0x7001
	ld bc,#0x0fff
	ld (hl),#0
	ldir
	ld a,#OFF
	out (SYL),a
	ld hl,#quiet		; no other part of the computer may interrupt
	ld b,#15
1$:	ld c,(hl)
	inc hl
	ld a,(hl)
	inc hl
	out (c),a
	djnz 1$
	ld a,#0xef
	ld i,a
	im 2
	call _setup
	ei
	jp _main_
quiet:	.db 0x18,3, 0x19,3, 0x1a,3, 0x1b,3	; clock chip
	.db 6,0x18, 7,0x18, 6,1, 6,0, 7,1, 7,0	; serial lines
	.db 10,7, 11,7				; parallel lines
	.db 0x18,0			; fourth channel: 2 MHz / 256 / 156 = 50 a second
	.db 0x1b,0xa7, 0x1b,156
	areas
; void outp(u8 port, u8 v)
_outp:	ld c,a
	out (c),l
	ret
	.area _HIGH (ABS)
	.org 0xee00
_tick:	.dw 0
open:	.db 0			; the screen memory is seen
late:	.db 0
scr:	.dw 0
irq:	keepall
	exx
	push bc
	push de
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld hl,#open
	ld a,(hl)
	or a
	inc hl
	jr z,1$
	inc (hl)		; later, when the program is seen again
	jr 2$
1$:	call _music
2$:	pop hl
	pop de
	pop bc
	exx
	backall
	ei
	reti
see:	ld a,#1
	ld (open),a
	ld a,#SEE
	out (SYL),a
	ret
hide:	ld a,#OFF
	out (SYL),a
	di
	xor a
	ld (open),a
	ei
	ret
; void find(void) : where is the screen memory, at 0000 or at 4000? Only before the clock starts
_find:	ld a,#0x55
	ld (0xc000),a
	ld a,(0x3000)
	ld b,a
	ld a,#SEE
	out (SYL),a
	ld hl,#0x0000
	ld a,(0x3000)
	cpl
	ld (0x3000),a
	ld a,#OFF
	out (SYL),a
	ld a,(0x3000)
	cp b
	ld a,b
	ld (0x3000),a
	jr z,1$			; the program was not touched, so the screen was there
	ld hl,#0x4000
1$:	ld (scr),hl
	ret
	.org 0xef00
	.dw irq,irq,irq,irq
; void wipe(void) : every line in its colour for "no point", nothing outside
_wipe:	call see
	ld hl,(scr)
	ld d,h
	ld e,l
	inc de
	ld bc,#0x7fff
	ld (hl),#0
	ldir
	ld hl,(scr)
	ld de,#42*128
	add hl,de
	ld bc,#_which
1$:	push bc
	ld a,(bc)
	ld c,a
	ld b,#0xec
	ld a,(bc)
	ld (hl),a
	ld d,h
	ld e,l
	inc de
	ld bc,#127
	ldir
	ex de,hl
	pop bc
	inc c
	ld a,c
	cp #172
	jr nz,1$
	call hide
	jp catch
; 32 bytes a line, 172 lines. Only what has changed goes to the screen: 4 bytes there for each byte here
_copy_out: call see
	ld hl,(scr)
	ld de,#42*128
	add hl,de
	ex de,hl
	ld bc,#_buf
	ld hl,#_old
	xor a
cl1:	push af
	push hl
	ld l,a
	ld h,#0xed
	ld a,(hl)
	ld (k1+1),a
	ld (k2+1),a
	pop hl
cl2:	ld a,(bc)
	cp (hl)
	jp nz,ch5
	inc bc
	inc hl
	inc de
	inc de
	inc de
	inc de
ch3:	ld a,l
	and #31
	jp nz,cl2
	pop af
	inc a
	cp #172
	jp nz,cl1
	call hide
catch:	ld hl,#late		; the steps of the tune that came in between
	ld a,(hl)
	or a
	ret z
	di
	dec (hl)
	call _music
	ei
	jp catch
ch5:	ld (hl),a
	push hl
	rrca
	rrca
	rrca
	and #0x1e
k1:	or #0
	ld l,a
	ld h,#0xec
	ld a,(hl)
	ld (de),a
	inc l
	inc de
	ld a,(hl)
	ld (de),a
	inc de
	ld a,(bc)
	add a,a
	and #0x1e
k2:	or #0
	ld l,a
	ld a,(hl)
	ld (de),a
	inc l
	inc de
	ld a,(hl)
	ld (de),a
	inc de
	pop hl
	inc bc
	inc hl
	jp ch3
