; start.asm : beginning, waiting, tone and the copy to the screen, PMD 85
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0x7f00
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
	ld h,0			; copies of the points for the screen: 4 tables of 256, two blocks of 3 points from one byte. The lowest bit is on the left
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
	ld b,7
s6:	add a,a
	jp nc,s7
	ld a,b
	or 0x38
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
	jp _main_
	SECTION code_compiler
	PUBLIC _copy_out,_clear_screen,_wait,_tone,_tick,_half,_dim
_wait:	ld bc,340		; a 250th of a second with 2.048 MHz
w1:	dec bc
	ld a,b
	or c
	jp nz,w1
	ret
_tone:	ld hl,(_half)		; about 16 ms
	ex de,hl
	ld hl,1300
t1:	ld b,d
	ld c,e
t2:	dec bc
	ld a,b
	or c
	jp nz,t2
	ld a,(level)
	xor 4
	ld (level),a
	out (0x86),a
	ld a,l
	sub e
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp nc,t1
	xor a
	ld (level),a
	out (0x86),a
	ret
; the 48 bytes of each line that are seen; the monitor of the computer keeps its own numbers in the other 16. The picture counts as empty from now on
_clear_screen: ld hl,0xc000
	xor a
e1:	ld b,48
e2:	ld (hl),a
	inc l
	dec b
	jp nz,e2
	ld bc,16
	add hl,bc
	ld a,h
	or a
	ld a,0
	jp nz,e1
	ld hl,_buf+512
	ld b,224
e3:	ld (hl),a
	inc hl
	ld (hl),a
	inc hl
	dec b
	jp nz,e3
	ret
; 64 by 56 blocks to the middle of the screen: only the bytes that are not the same as in the picture before
_copy_out: ld bc,_buf
	ld de,0xc008
	ld hl,_dim
	ld (dimp),hl
	ld a,56
	ld (lines),a
o1:	ld hl,(dimp)
	ld a,(hl)
	inc hl
	ld (dimp),hl
	ld (o4+1),a
	ld h,b
	inc h
	inc h
	ld l,c
o2:	ld a,(bc)
	cp (hl)
	jp z,o5
	ld (hl),a
	push bc
	push hl
	ld c,a
	ld b,WIDE/256
	ex de,hl
o3:	ld a,(bc)
o4:	or 0
	ld de,64
	ld (hl),a
	add hl,de
	ld (hl),a
	add hl,de
	ld (hl),a
	add hl,de
	ld (hl),a
	add hl,de
	dec h
	inc l
	inc b
	ld a,b
	cp WIDE/256+4
	jp nz,o3
	ex de,hl
	pop hl
	pop bc
	jp o6
o5:	ld a,e
	add a,4
	ld e,a
o6:	inc bc
	inc hl
	ld a,c
	and 7
	jp nz,o2
	inc d
	ld e,8
	ld hl,lines
	dec (hl)
	jp nz,o1
	ret
	SECTION bss_compiler
_tick:	defs 2
_half:	defs 2
_dim:	defs 56
level:	defs 1
lines:	defs 1
dimp:	defs 2
