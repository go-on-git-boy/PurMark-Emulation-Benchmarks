; heathstart.asm : a small start file of our own for the Heathkit H8 and H89, in place of the maker's monitor program, only for testing.
; It counts its clock at 201B, 500 times a second, and then calls 201F if bit 0 of 2008 is set. Else it waits until the emulator puts the program into the memory
	ORG 0
	di
	ld sp,0x2200
	jp begin
	defs 8-$
	push af			; the clock
	push bc
	push de
	push hl
	ld hl,(0x201b)
	inc hl
	ld (0x201b),hl
	ld a,ACK_
	out (PORT_),a
	ld a,(0x2008)
	rrca
	call c,0x201f
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
begin:	xor a
	ld (0x2008),a
	ld a,ACK_
	out (PORT_),a
	ei
wait:	jp wait
