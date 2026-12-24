; disk.inc : reads a whole track of nine sectors. c = track, hl = where to; hl is moved on
	.macro	send v
	ld a,v
	call put
	.endm
track:	push hl
	send #3			; the drive's times, and: no DMA
	send #0xaf
	send #3
	ld hl,#0
0$:	send #4			; until the drive is ready; after more than a second the motor is started again
	send #0
	call get
	bit 5,a
	jr nz,6$
	inc hl
	bit 6,h
	jr z,0$
	ld h,#0
	ld a,#10
	out (0xf8),a
	ex (sp),hl
	ex (sp),hl
	dec a
	out (0xf8),a
	jr 0$
6$:
	send #0x0f		; go to the track
	send #0
	send c
1$:	send #8			; until it is there
	call get
	bit 5,a
	push af
	bit 7,a			; "no news" is an answer of one byte
	call z,get
	pop af
	jr z,1$
5$:	pop hl
	push hl
	send #0x46		; read
	send #0
	send c
	send #0
	send #1
	send #2
	send #LAST
	send #0x2a
	send #0xff
	push bc
	ld c,#1
2$:	in a,(0)
	add a,a
	jr nc,2$
	and #0x40		; still reading?
	jr z,3$
	ini
	jr 2$
3$:	pop bc
	call get
	call get		; it only complains that there is no tenth sector
	and #0x7f
	push af
	ld b,#5
4$:	call get
	djnz 4$
	pop af
	jr nz,5$		; once more
	pop af
	ret
put:	push af
1$:	in a,(0)
	add a,a
	jr nc,1$
	pop af
	out (1),a
	ex (sp),hl		; a little time
	ex (sp),hl
	ret
get:	in a,(0)
	add a,a
	jr nc,get
	in a,(1)
	ex (sp),hl
	ex (sp),hl
	ret
