; heathterm.asm : a small program of our own for the terminal of the Heathkit computers (Z80), in place of the maker's, only for testing.
; It knows letters, line feed, return, tabulator, bell, escape H (corner) and escape E (clear)
	ORG 0
	di
	ld sp,0x4100
	jp begin
	defs 0x38-$
	push af			; a letter has come: into the store of 64
	push hl
	in a,(0x42)
	in a,(0x40)
	ld hl,(0x4000)
	ld (hl),a
	inc l
	res 6,l
	ld (0x4000),hl
	pop hl
	pop af
	ei
	ret
begin:	ld hl,CRT
	ld b,0
b1:	ld a,b
	out (0x60),a
	ld a,(hl)
	out (0x61),a
	inc hl
	inc b
	ld a,b
	cp 16
	jr nz,b1
	ld hl,0x4080		; store: 4080 to 40BF
	ld (0x4000),hl
	ld (0x4002),hl
	ld a,0x80
	out (0x43),a
	ld a,20
	out (0x40),a
	xor a
	out (0x41),a
	ld a,3
	out (0x43),a
	ld a,1
	out (0x41),a
	ld a,0x0b
	out (0x44),a
	im 1
	xor a
	ld (0x4006),a
	call clear
	ei
main:	ld hl,(0x4002)
m1:	ld a,(0x4000)
	cp l
	jr z,m1
	ld c,(hl)
	inc l
	res 6,l
	ld (0x4002),hl
	call one
	call cursor
	jr main
; 4004 = column, 4005 = line, 4006 = an escape has come
one:	ld a,(0x4006)
	or a
	ld a,c
	jr z,o1
	xor a
	ld (0x4006),a
	ld a,c
	cp 'H'
	jr z,home
	cp 'E'
	ret nz
clear:	ld hl,0xc000
	ld de,0xc001
	ld bc,1999
	ld (hl),32
	ldir
home:	ld hl,0
	ld (0x4004),hl
	ret
o1:	cp 32
	jr c,o3
	call place
	ld (hl),c
	ld a,(0x4004)
	cp 79
	ret z
	inc a
	ld (0x4004),a
	ret
o3:	cp 27
	jr nz,o4
	ld (0x4006),a
	ret
o4:	cp 13
	jr nz,o5
	xor a
	ld (0x4004),a
	ret
o5:	cp 10
	jr nz,o6
	ld a,(0x4005)
	cp 24
	ret z
	inc a
	ld (0x4005),a
	ret
o6:	cp 9
	jr nz,o7
	ld a,(0x4004)
	or 7
	inc a
	cp 80
	ret nc
	ld (0x4004),a
	ret
o7:	cp 7
	ret nz
	out (0xe0),a
	ret
place:	ld a,(0x4005)		; hl = C000 + line * 80 + column
	add a,a
	add a,a
	add a,a
	ld l,a
	ld h,0
	add hl,hl
	ld d,h
	ld e,l
	add hl,hl
	add hl,hl
	add hl,de
	ld de,(0x4004)
	ld d,0
	add hl,de
	ld de,0xc000
	add hl,de
	ret
cursor:	call place
	ld a,14
	out (0x60),a
	ld a,h
	and 7
	out (0x61),a
	ld a,15
	out (0x60),a
	ld a,l
	out (0x61),a
	ret
CRT:	defb 95,80,83,8,26,0,25,25,0,9,8,9,0,0,0,0
