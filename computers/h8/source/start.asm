; start.asm : beginning and clock, Heathkit H8
	SECTION code_start
	EXTERN _main_,_buf,pump
	di
	ld sp,0x5ff0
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
	ld hl,QUEUE_
	ld (head),hl
	ld (tail),hl
	ld a,0x4e		; the serial card: eight bits, one stop bit, 16 beats of its clock for a bit
	call serial
	xor a			; how fast is it wired? Two empty letters take 2 ms at 9600 bits a second and 33 ms at 600
	out (0xfa),a
b1:	in a,(0xfb)
	and 1
	jp z,b1
	xor a
	out (0xfa),a
	ld hl,0
b2:	inc hl
	in a,(0xfb)
	and 4
	jp z,b2
	ld a,h
	cp 2
	ld a,0x4d		; slow: one beat for a bit, so 600 turns into 9600
	call nc,serial
	ld hl,(0x201b)
	ld (last),hl
	ld a,0xc3		; the monitor program counts its clock at 201B, 500 times a second, and then calls 201F if bit 0 of 2008 is set
	ld (0x201f),a
	ld hl,pump
	ld (0x2020),hl
	ld hl,0x2008
	ld a,(hl)
	or 1
	ld (hl),a
	ei
	jp _main_
	SECTION code_compiler
	PUBLIC _now,head,tail
serial:	push af
	xor a
	out (0xfb),a
	out (0xfb),a
	out (0xfb),a
	ld a,0x40
	out (0xfb),a
	pop af
	out (0xfb),a
	ld a,0x27
	out (0xfb),a
	ret
; eight beats of the clock are one tick
_now:	ld hl,(last)
	ex de,hl
	di
	ld hl,(0x201b)
	ei
	ld a,l
	sub e
	ld c,a
	ld a,h
	sbc a,d
	ld b,a			; bc = so many beats have gone
	ld a,c
	and 0xf8
	ld l,a			; the rest stays for the next time
	ld h,b
	add hl,de
	ld (last),hl
	ld a,c			; bc / 8
	ld d,3
n1:	ld a,b
	or a
	rra
	ld b,a
	ld a,c
	rra
	ld c,a
	dec d
	jp nz,n1
	ld hl,(_tick)
	add hl,bc
	ld (_tick),hl
	ret
	SECTION shapes_page
	PUBLIC shapes
	ALIGN 8
shapes:	defb 0x20,0x5f,0x2d,0x3d,0x27,0x3a,0x22,0x23	; nothing, below, middle, both, above, above and below, upper two, all
	SECTION bss_compiler
	PUBLIC _tick
_tick:	defs 2
last:	defs 2
head:	defs 2
tail:	defs 2
