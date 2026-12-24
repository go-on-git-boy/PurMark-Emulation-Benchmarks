; the tune is written for an SN76489: this turns it into the registers of an AY-3-8910
_note::	push bc
	ld c,a
	bit 7,a
	jr nz,1$
	ld a,(latch)		; the high part of a tone
	rrca
	rrca
	rrca
	rrca
	and a,#7
	cp a,#6
	jr nc,9$
	or a,#1
	ld b,a			; register 1, 3 (tones are 0, 2, 4 in the latch)
	ld a,c
	and a,#0x0F
	push af
	call 8$			; low register needs both parts
	ld a,(low)
	and a,#0x0F
	ld c,a
	pop af
	rlca
	rlca
	rlca
	rlca
	or a,c
	ld c,a
	ld a,b
	dec a
	call ayout
	ld a,(ayhi)
	rrca
	rrca
	rrca
	rrca
	and a,#3
	ld c,a
	ld a,b
	call ayout
	jr 9$
8$:	ld a,c
	ld (ayhi),a
	ret
1$:	ld (latch),a
	and a,#0x70
	cp a,#0x00
	jr z,2$
	cp a,#0x20
	jr z,2$
	cp a,#0x60
	jr z,9$
	cp a,#0x40
	jr z,9$
	rrca			; loudness: 1, 3, 5, 7 to register 8, 9, 10 (noise)
	rrca
	rrca
	rrca
	and a,#7
	dec a
	rrca
	add a,#8
	cp a,#11
	jr c,3$
	ld a,#10
3$:	ld b,a
	ld a,c
	cpl
	and a,#15
	ld c,a
	ld a,b
	call ayout
	ld a,#6
	ld c,#9
	call ayout
	ld a,#7
	ld c,#0x9C		; tones on A and B, noise on C
	call ayout
	jr 9$
2$:	ld a,c
	ld (low),a
9$:	pop bc
	ret
	.area _BSS
latch:	.ds 1
low:	.ds 1
ayhi:	.ds 1
	.area _CODE
