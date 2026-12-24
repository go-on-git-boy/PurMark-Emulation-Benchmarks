; an own ROM for the drives' processor, for testing: only what a start needs (commands 0, 2, 3, 6)
	.module sub
	.area _HEADER (ABS)
	.org 0
	di
	ld sp,#0x7ff0
	ld a,#0x91
	out (0xff),a
	xor a
	out (0xfe),a
	jp go
	.org 0x38
	ei
	ret
	.org 0x40
go:	ld a,#0xff		; motors on
	out (0xf8),a
	im 0
	ld hl,#spec
	ld b,#3
	call cmd
loop:	in a,(0xfe)		; attention?
	bit 3,a
	jr z,loop
	call get
	or a
	jr z,loop
	cp #2
	jr z,read
	cp #3
	jr z,give
	cp #6
	jr nz,loop
	ld a,#0x40
	call put
	jr loop
give:	ld hl,#0x5000
	ld a,(0x4000)
	ld d,a
	ld b,#0
1$:	ld a,(hl)
	inc hl
	call put
	djnz 1$
	dec d
	jr nz,1$
	jr loop
read:	ld hl,#0x4000
	ld b,#4
1$:	call get
	ld (hl),a
	inc hl
	djnz 1$
	ld a,(0x4002)		; seek
	ld d,a
	srl a
	ld (0x4012),a
	ld a,#0x0f
	ld (0x4010),a
	xor a
	ld (0x4011),a
	ld hl,#0x4010
	ld b,#3
	call cmd
2$:	ld a,#8			; until it is there
	call out1
	call in1
	ld e,a
	cp #0x80
	jr z,2$
	call in1
	bit 5,e
	jr z,2$
	ld ix,#0x4010
	ld 0(ix),#0x46
	ld a,d
	and #1
	ld 3(ix),a
	add a,a
	add a,a
	ld 1(ix),a
	ld a,(0x4012)
	ld 2(ix),a
	ld a,(0x4003)
	ld 4(ix),a
	ld 5(ix),#1
	ld 6(ix),#16
	ld 7(ix),#14
	ld 8(ix),#0xff
	ld hl,#0x4010
	ld b,#9
	call cmd
	ld hl,#0x5000
	ld a,(0x4000)
	ld d,a
	ld b,#0
3$:	in a,(0xfa)
	and #0xa0
	cp #0xa0
	jr nz,3$
	in a,(0xfb)
	ld (hl),a
	inc hl
	djnz 3$
	dec d
	jr nz,3$
	in a,(0xf8)		; enough
	ld b,#7
4$:	call in1
	djnz 4$
	jp loop
spec:	.db 3,0xdf,3
cmd:	ld a,(hl)
	inc hl
	call out1
	djnz cmd
	ret
out1:	ld c,a
1$:	in a,(0xfa)
	and #0xc0
	cp #0x80
	jr nz,1$
	ld a,c
	out (0xfb),a
	ret
in1:	in a,(0xfa)
	and #0xc0
	cp #0xc0
	jr nz,in1
	in a,(0xfb)
	ret
get:	ld a,#0x0b
	out (0xff),a
1$:	in a,(0xfe)
	rrca
	jr nc,1$
	ld a,#0x0a
	out (0xff),a
	in a,(0xfc)
	ld c,a
	ld a,#0x0d
	out (0xff),a
2$:	in a,(0xfe)
	rrca
	jr c,2$
	ld a,#0x0c
	out (0xff),a
	ld a,c
	ret
put:	ld c,a
1$:	in a,(0xfe)
	bit 1,a
	jr z,1$
	ld a,c
	out (0xfd),a
	ld a,#9
	out (0xff),a
2$:	in a,(0xfe)
	bit 2,a
	jr z,2$
	ld a,#8
	out (0xff),a
3$:	in a,(0xfe)
	bit 2,a
	jr nz,3$
	ret
