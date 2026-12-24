; start.asm : beginning, clock, tone and the copy to the display, TRS-80 Model 100
	SECTION code_start
	EXTERN _main_,_buf
	di
	ld sp,0xf400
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
	ld a,0x43		; both ports of the 8155 are outputs
	out (0xb8),a
	xor a			; the clock chip gives 64 beats a second
	out (0xb9),a
	ld a,4
	out (0xe8),a
	xor a
	out (0xe8),a
	ld a,0xff		; all ten chips of the display: count up, begin with page 0, on
	out (0xb9),a
	ld a,0xef
	out (0xba),a
	ld a,0x3b
	out (0xf0),a
	ld b,0
s2:	dec b
	jp nz,s2
	ld a,0x3e
	out (0xf0),a
s3:	dec b
	jp nz,s3
	ld a,0x39
	out (0xf0),a
s4:	dec b
	jp nz,s4
	ld a,0xec
	out (0xba),a
	jp _main_
	SECTION code_compiler
	PUBLIC _poll,_copy_out,_tone,_tick,_half,_lcd_out,_lx,_lp,_lv
; a beat stays noted in the processor until it is asked for: that is the clock
_poll:	push af
	IFDEF TAP
	in a,(0x70)
	ENDIF
	defb 0x20		; RIM
	and 0x40
	jp z,p1
	ld a,0x10
	defb 0x30		; SIM: forget it
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
p1:	pop af
	ret
_tone:	ld hl,(_half)		; about 14 ms
	ex de,hl
	ld hl,1300
t1:	ld b,d
	ld c,e
t2:	dec bc
	ld a,b
	or c
	jp nz,t2
	call _poll
	ld a,(level)
	xor 0x20
	ld (level),a
	or 0xcc
	out (0xba),a
	ld a,l
	sub e
	ld l,a
	ld a,h
	sbc a,d
	ld h,a
	jp nc,t1
	ret
; the display has ten chips of 50 by 32 points. To the chip and the place for column _lx, line of letters _lp. B, C, E are kept
seek:	push bc
	ld a,(_lx)
	ld b,0
k1:	cp 50
	jp c,k2
	sub 50
	inc b
	jp k1
k2:	ld c,a
	ld a,49
	sub c
	ld (left),a
	ld a,(_lp)
	cp 4
	jp c,k3
	sub 4
	ld h,a
	ld a,b
	add a,5
	ld b,a
	ld a,h
k3:	rrca
	rrca
	or c
	ld c,a
	ld a,b
	add a,a
	add a,CHIPS%256
	ld l,a
	ld a,CHIPS/256
	adc a,0
	ld h,a
	ld a,(hl)
	out (0xb9),a
	inc hl
	ld a,(hl)
	out (0xba),a
k4:	in a,(0xf0)
	add a,a
	jp c,k4
	ld a,c
	out (0xf0),a
	pop bc
	ret
CHIPS:	defb 1,0xec,2,0xec,4,0xec,8,0xec,16,0xec,32,0xec,64,0xec,128,0xec,0,0xed,0,0xee
_lcd_out: call seek
	ld a,(_lv)
	ld e,a
put1:	in a,(0xf0)
	add a,a
	jp c,put1
	ld a,e
	out (0xf1),a
	ret
; the next column, points in E
emit:	ld hl,left
	dec (hl)
	jp p,put1
	push de
	call seek
	pop de
	jp put1
; 64 by 56 blocks, each two points wide, to the middle of the display
_copy_out: ld bc,_buf
	xor a
	ld (_lp),a
o1:	ld a,56
	ld (_lx),a
	ld a,0
	ld (left),a
o2:	call _poll
	push bc
	ld h,b			; eight lines, one below the other
	ld l,c
	ld de,eight
	ld b,8
o3:	ld a,(hl)
	ld (de),a
	inc de
	ld a,l
	add a,8
	ld l,a
	dec b
	jp nz,o3
	ld b,8
o4:	ld hl,eight
	ld c,8
o5:	ld a,(hl)
	rlca
	ld (hl),a
	ld a,e
	rra
	ld e,a
	inc hl
	dec c
	jp nz,o5
	call emit
	call next
	call emit
	call next
	dec b
	jp nz,o4
	pop bc
	inc c
	ld a,c
	and 7
	jp nz,o2
	ld a,c			; the next line of letters
	add a,56
	ld c,a
	jp nc,o6
	inc b
o6:	ld hl,_lp
	inc (hl)
	ld a,(hl)
	cp 7
	jp nz,o1
	ret
next:	ld hl,_lx
	inc (hl)
	ret
	SECTION bss_compiler
_tick:	defs 2
_half:	defs 2
_lx:	defs 1
_lp:	defs 1
_lv:	defs 1
level:	defs 1
left:	defs 1
eight:	defs 8
