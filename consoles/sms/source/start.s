; start.s : start of the program, the interrupts (kernel.s, made by kern.py), and the loops that have to be fast
	.module start
	.globl _main,s__INITIALIZER,l__INITIALIZER,s__INITIALIZED
	.include "defs.s"
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _HEAD (ABS)
	.org 0
	di
	im 1
	jp start
	.org 0x38
	jp (iy)
	.org 0x66
	retn
	.org 0x100
start:	ld sp,#0xDFF0
	ld hl,#0xC000
	ld de,#0xC001
	ld bc,#0x1FEF
	ld (hl),#0
	ldir
	xor a
	ld (0xFFFC),a
	ld (0xFFFD),a
	inc a
	ld (0xFFFE),a
	ld a,#BANK_MUSIC
	ld (0xFFFF),a
	ld hl,#psg0
	ld bc,#0x0B7F
	otir
	ld hl,#s__INITIALIZER
	ld de,#s__INITIALIZED
	ld bc,#l__INITIALIZER
	ld a,b
	or c
	jr z,1$
	ldir
1$:	ld a,#1
	ld (_cbank),a
	ld (_off_),a
	ld hl,#regs
	ld bc,#0x16BF
	otir
	exx
	ld b,#95
	ld hl,#silence
	exx
	.if GG
	ld a,#0xFF
	out (6),a
	.endif
	ld iy,#up_n
	in a,(0xBF)
	ei
	call _main
2$:	jr 2$
psg0:	.db 0x80,0,0xA0,0,0xC0,0,0x9F,0xBF,0xDF,0xFF
	.db 0xE4
regs:	.db 0x36,0x80,0xA2,0x81,0xFF,0x82,0xFF,0x83,0xFF,0x84,0xFF,0x85,SPR_REG,0x86,0x00,0x87,0,0x88,0,0x89,1,0x8A
	.area _CODE
	.globl _tick,_shown,_ready,_off_,_x_top,_nt_top,_pal_top,_pal_low,_x_ptr,_nt_ptr,_vbank,_cbank,_vsp,_vtiles,_split,_m_on,_m_bank,_m_left
	.include "kernel.s"
; after the last pair of bytes: some 400 cycles until the first line of the next picture. HL', the music, is what the other set of registers holds
	ld a,(_ready)
	or a
	jr z,1$
	xor a
	ld (_ready),a
	ld hl,(_tick)
	ld (_shown),hl
1$:	exx
	ld a,(_m_on)
	or a
	jr nz,2$
	ld hl,#silence
	jr 4$
2$:	dec a			; 2: it begins now
	jr z,7$
	ld (_m_on),a
	ld a,#BANK_MUSIC
	jr 8$
7$:	ld a,(_m_left)
	dec a
	jr nz,3$
	ld a,(_m_bank)
	inc a
	cp #BANK_MUSIC+45	; the end of the song: silence
	jr z,9$
	jr 8$
9$:	xor a
	ld (_m_on),a
	ld hl,#silence
	jr 4$
8$:	ld (_m_bank),a
	ld (0xFFFF),a
	ld hl,#0x8000
	ld a,#62
3$:	ld (_m_left),a
	or a,#0x80
	ld e,a
	ld d,#0xBF
	ld a,(de)
	out (0x7F),a
4$:	ld a,(_split)
	or a
	jr z,5$
	ld b,a
	ld iy,#up_s
	jr 6$
5$:	ld b,#95
	ld iy,#up_n
6$:	exx
	pop bc
	pop de
	pop hl
	ex af,af'
	ei
	ret
; ei(_music_on) : from the next picture on
	.globl _music_on
_music_on::
	ld a,#2
	ld (_m_on),a
	ret
silence: .rept 131
	.db 0x9F,0xBF
	.endm
	.include "fast.s"
	.area _HOME
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
_tick::	.ds 2
_shown:: .ds 2
_ready:: .ds 1
_off_::	.ds 1
_x_top:: .ds 1
_nt_top:: .ds 1
_pal_top:: .ds 2
_pal_low:: .ds 2
_x_ptr:: .ds 2
_nt_ptr:: .ds 2
_vbank:: .ds 1
_cbank:: .ds 1
_vsp:: .ds 2
_vtiles:: .ds 2
_split:: .ds 1
_m_on::	.ds 1
_m_bank:: .ds 1
_m_left:: .ds 1
_spsave: .ds 2
	.area _INITIALIZED
