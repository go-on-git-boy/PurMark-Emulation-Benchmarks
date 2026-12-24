; start.s : beginning, interrupt and the copy to the screen, Sharp MZ-2500. The program is in the memory from 0000 on
	.module start
	.include "regs.inc"
	.globl _main_,_setup,_tick,_music,_buf,_copy_out,_outp,_colour,_bank
	.area _HEADER (ABS)
	.org 0x0000
	di
	jp begin
	.org 0x0040		; the interrupt of the picture, 60 times a second
	.dw irq
	.org 0x0050
begin:	ld sp,#0x7ff0
	xor a			; the first 48 KB in their usual order
	out (0xb4),a
	ld b,#6
1$:	out (0xb5),a
	inc a
	djnz 1$
	ld hl,#0x7000
	ld de,#0x7001
	ld bc,#0x0fff
	ld (hl),#0
	ldir
	call _setup
	xor a
	ld i,a
	im 2
	ld a,#0x88		; only the picture may interrupt, its number is 40
	out (0xc6),a
	ld a,#0x40
	out (0xc7),a
	ei
	jp _main_
	areas
irq:	keepall
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	call _music
	backall
	ei
	reti
_buf	= 0xa000
; void outp(u8 port, u8 v)
_outp:	ld c,a
	ld b,#0
	out (c),l
	ret
; void bank(u8 v) : which 8 KB are seen at 8000
_bank:	ld l,a
	ld a,#4
	out (0xb4),a
	ld a,l
	out (0xb5),a
	ret
; void colour(u8 n, u8 v)
_colour: ld b,a
	ld c,#0xae
	out (c),l
	ret
; 32 bytes a line, 172 lines, turned: here the lowest bit is on the left
_copy_out: ld bc,#_buf
	ld de,#0x8000+14*40+4
	ld h,#>turn
	ld a,#172
1$:	ex af,af'
	.rept 32
	ld a,(bc)
	ld l,a
	ld a,(hl)
	ld (de),a
	inc bc
	inc de
	.endm
	ld a,e
	add a,#8
	ld e,a
	jr nc,2$
	inc d
2$:	ex af,af'
	dec a
	jp nz,1$
	ret
	.area _TURN (ABS)
	.org 0x0100
turn:
	.db 0,128,64,192,32,160,96,224,16,144,80,208,48,176,112,240
	.db 8,136,72,200,40,168,104,232,24,152,88,216,56,184,120,248
	.db 4,132,68,196,36,164,100,228,20,148,84,212,52,180,116,244
	.db 12,140,76,204,44,172,108,236,28,156,92,220,60,188,124,252
	.db 2,130,66,194,34,162,98,226,18,146,82,210,50,178,114,242
	.db 10,138,74,202,42,170,106,234,26,154,90,218,58,186,122,250
	.db 6,134,70,198,38,166,102,230,22,150,86,214,54,182,118,246
	.db 14,142,78,206,46,174,110,238,30,158,94,222,62,190,126,254
	.db 1,129,65,193,33,161,97,225,17,145,81,209,49,177,113,241
	.db 9,137,73,201,41,169,105,233,25,153,89,217,57,185,121,249
	.db 5,133,69,197,37,165,101,229,21,149,85,213,53,181,117,245
	.db 13,141,77,205,45,173,109,237,29,157,93,221,61,189,125,253
	.db 3,131,67,195,35,163,99,227,19,147,83,211,51,179,115,243
	.db 11,139,75,203,43,171,107,235,27,155,91,219,59,187,123,251
	.db 7,135,71,199,39,167,103,231,23,151,87,215,55,183,119,247
	.db 15,143,79,207,47,175,111,239,31,159,95,223,63,191,127,255
	.area _CODE
