; start.s : start of the program, the interrupt at the end of a picture and what sdcc wants from its library.
; tlcs.py turns it into the Neo Geo Pocket's own instructions
	.globl _main
start:	di
	ld xsp,#0x6C00
	ld xix,#0
	ld xiy,#0
	ld xiz,#0x200000
	ld xbc,#0
	ld xde,#0x4000		; the constants into the memory
	ld xhl,#CONST_FROM
	ld bc,#CONST_LEN
	ldir
	ld xhl,#DATA_AT		; the variables are 0
	ld bc,#DATA_LEN
1$:	ld (hl),#0
	inc hl
	dec bc
	ld a,b
	or a,c
	jr nz,1$
	ld xde,#0
	ld hl,#frame
	ld (0x6FCC),hl
	ld hl,#0x20
	ld (0x6FCE),hl
	ld xhl,#0
	ldb 0x20,0x80		; clock 0 counts the lines, each one lets the copying machine write one line's place
	ldb 0x24,0
	ldb 0x22,1
	call _setup
	ei
	call _game
2$:	jr 2$
; a picture is over
frame:	pushl xwa
	pushl xbc
	pushl xde
	pushl xhl
	pushl xix
	pushl xiy
	pushl xiz
	ld xbc,#0
	ld xde,#0
	ld xhl,#0
	ld xix,#0
	ld xiy,#0
	ld xiz,#0x200000
	call _vblank_c
	ld a,(_lines_on)
	or a,a
	jr z,3$
	ldb 0x20,0x80
	ld xwa,#0
	ld wa,(_lines_at)
	ldc 0x00,xwa
	ld xwa,#0x8032
	ldc 0x10,xwa
	ld wa,#200		; more than a picture has: at 0 an interrupt would come
	ldc 0x20,wa
	ld a,#9			; words, the source goes on, the target stays
	ldc 0x22,a
	ldb 0x7C,0x10
	ldb 0x20,0x81
	jr 4$
3$:	ldb 0x20,0x80
	ldb 0x7C,0
4$:	ldb 0x6F,0x4E		; the guard dog
	popl xiz
	popl xiy
	popl xix
	popl xhl
	popl xde
	popl xbc
	popl xwa
	reti
; c_n words from c_hi:c_from to c_to
_copy_words:
	ld xhl,#0
	ld hl,(_c_from)
	ld de,(_c_to)
	ld bc,(_c_n)
	ld wa,(_c_hi)
	toupper hl,wa
	ldirw
	extz xhl
	extz xde
	ret
__divuint:
	ld wa,hl
	extz xwa
	div xwa,de
	ld de,wa
	ret
__moduint:
	ld wa,hl
	extz xwa
	div xwa,de
	upper de,wa
	ret
__moduchar:
	ld h,#0
	ld de,hl
	ld l,a
	ld wa,hl
	extz xwa
	div xwa,de
	upper de,wa
	ret
__divsint:
	ld wa,hl
	exts xwa
	divs xwa,de
	ld de,wa
	ret
__modsint:
	ld wa,hl
	exts xwa
	divs xwa,de
	upper de,wa
	ret
