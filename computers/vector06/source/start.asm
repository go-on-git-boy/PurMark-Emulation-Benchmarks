; start.asm : beginning, clock, tune and the copy to the screen, Vector-06C
	SECTION code_start
	EXTERN _main_,_buf
	di
	xor a
	out (0x10),a		; no other memory in the way
	ld sp,0x8000
	ld hl,CLEAR_FROM	; nothing in the memory of the game
	ld de,CLEAR_TO
s1:	ld (hl),0
	inc hl
	ld a,l
	cp e
	jp nz,s1
	ld a,h
	cp d
	jp nz,s1
	ld a,0xc3
	ld (0x38),a
	ld hl,irq
	ld (0x39),hl
	ld a,0x88		; the first 8255: port A and B out
	out (0),a
	ld a,0xff		; the first line is on top
	out (3),a
	ld a,0x10		; once to the wide picture and back: MAME shows the normal one at half its width otherwise
	out (2),a
	xor a
	out (2),a
	ld h,0			; copies of the points for the screen: 4 tables of 256, two blocks of 4 points from one byte
s2:	ld l,0
s3:	ld a,l
	ld c,h
	inc c
s4:	dec c
	jp z,s5
	add a,a
	add a,a
	jp s4
s5:	ld b,0
	add a,a
	jp nc,s6
	ld b,0xf0
s6:	add a,a
	jp nc,s7
	ld a,b
	or 0x0f
	ld b,a
s7:	push hl
	ld a,h
	add a,WIDE/256
	ld h,a
	ld (hl),b
	pop hl
	inc l
	jp nz,s3
	inc h
	ld a,h
	cp 4
	jp nz,s2
	call _quiet
	ei
	jp _main_
	SECTION code_compiler
	PUBLIC _band,_bv,_bn,_bp,_copy_out,_palette,_quiet,_tick,_play,_beat,_note,_pal
irq:	push af
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	ld hl,palw		; the colours can only be set here, while the picture is not drawn
	ld a,(hl)
	or a
	call nz,colours
	ld a,(_play)
	or a
	jp z,i9
	ld hl,_beat
	ld a,(hl)
	inc (hl)
	or a
	jp nz,i5
	push de
	ld a,(_note)
	inc a
	ld (_note),a
	and 31
	add a,a
	ld e,a
	ld d,0
	ld hl,TUNE
	add hl,de
	ld a,0x36
	out (8),a
	ld a,(hl)
	out (0x0b),a
	inc hl
	ld a,(hl)
	out (0x0b),a
	pop de
	jp i9
i5:	cp 5
	jp nz,i6
	ld a,0x36		; the end of the note
	out (8),a
i6:	cp 6
	jp c,i9
	ld (hl),0
i9:	pop hl
	pop af
	ei
	ret
colours: ld (hl),0
	push bc
	push de
	ld hl,_pal+15
	ld d,15
k1:	ld a,d
	out (2),a
	ld a,(hl)
	out (0x0c),a
	nop
	nop
	out (0x0c),a
	dec hl
	dec d
	jp p,k1
	pop de
	pop bc
	ret
_palette: ld a,1
	ld (palw),a
p1:	ld a,(palw)
	or a
	jp nz,p1
	ret
; bn times 8 lines from bp down, over the whole width, with bv
_band:	ld hl,(_bp)
	ld c,32
b1:	push hl
	ld a,(_bn)
	ld b,a
	ld a,(_bv)
b2:	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	ld (hl),a
	dec l
	dec b
	jp nz,b2
	pop hl
	inc h
	dec c
	jp nz,b1
	ret
_quiet:	ld a,0x36		; a new way of counting without a number: silence
	out (8),a
	ld a,0x76
	out (8),a
	ld a,0xb6
	out (8),a
	ret
; 64 by 56 blocks to the first plane, a column of 8 points at a time, from the top. The stack writes two bytes at once
	MACRO blockrow
	ld a,(de)
	ld l,a
	ld b,(hl)
	ld c,b
	push bc
	push bc
	ld a,e
	add a,8
	ld e,a
	ENDM
	MACRO rows8
	blockrow
	blockrow
	blockrow
	blockrow
	blockrow
	blockrow
	blockrow
	blockrow
	ENDM
_copy_out: ld hl,0
	add hl,sp
	ld (oldsp+1),hl
	ld hl,_buf
	ld (from),hl
	ld hl,0x8100		; the top of the column
	ld (to),hl
o1:	ld h,WIDE/256
o2:	push hl			; on the usual stack
	ld hl,(from)
	ex de,hl
	ld hl,0
	add hl,sp
	ld (mid+1),hl
	pop hl
	push hl
	ld b,h
	ld hl,(to)
	ld sp,hl
	inc h
	ld (to),hl
	ld h,b
	rows8
	rows8
	rows8
	rows8
	inc d
	rows8
	rows8
	blockrow
	blockrow
	blockrow
	blockrow
	blockrow
	di			; an interrupt here would write below the picture
	blockrow
	blockrow
	blockrow
mid:	ld sp,0
	ei
	pop hl
	inc h
	ld a,h
	cp WIDE/256+4
	jp nz,o2
	ld hl,from
	inc (hl)
	ld a,(hl)
	cp 8
	jp nz,o1
oldsp:	ld sp,0
	ret
TUNE:	defw 5727,4545,3822,2863,3822,4545,3822,4545
	defw 6428,5102,4290,3214,4290,5102,4290,5102
	defw 7645,5727,4545,3822,4545,5727,4545,5727
	defw 6810,5727,4290,3405,4290,5727,5102,4290
	SECTION bss_compiler
_tick:	defs 2
_play:	defs 1
_beat:	defs 1
_note:	defs 1
palw:	defs 1
_bv:	defs 1
_bn:	defs 1
_bp:	defs 2
_pal:	defs 16
from:	defs 2
to:	defs 2
