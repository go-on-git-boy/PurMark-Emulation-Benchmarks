; boot.s : the first sector of the disk, loaded to 0x8000 by the computer, started at 0x8009. Loads the rest: 512 bytes a sector, 10 a track, first side
	.module boot
	.area _BOOT (ABS)
	.org 0x8000
	.ds 9
	di
	ld sp,#0x9000
	ld a,#0x24		; memory in the lower half
	out (0xfa),a
	ld hl,#0
	ld de,#0x0402		; track, sector
next:	push hl
seek:	in a,(0xe1)		; the right track?
	cp d
	jr z,read
	ld a,d
	out (0xe3),a
	ld a,#0x1b
	out (0xe0),a
	call wait
	jr read
read:	ld a,e
	out (0xe2),a
	pop hl
	push hl
	ld a,#0x80
	out (0xe0),a
	ld b,#20
1$:	djnz 1$
2$:	in a,(0xe0)
	bit 1,a
	jr nz,3$
	rrca
	jr c,2$
	jr 4$
3$:	in a,(0xe3)
	ld (hl),a
	inc hl
	jr 2$
4$:	in a,(0xe0)
	and #0x1c
	jr nz,read		; again after an error
	pop bc
	inc e
	ld a,e
	cp #11
	jr nz,5$
	ld e,#1
	inc d
5$:	ld a,h
count:	cp #0x60
	jr c,next
	jp 0
wait:	ld b,#20
1$:	djnz 1$
2$:	in a,(0xe0)
	rrca
	jr c,2$
	ret
	.org 0x8100
	.ascii "BOO"
	.db 0xd4
