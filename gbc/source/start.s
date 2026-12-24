; start.s : start of the program, the interrupts, and the parts that count
	.module start
	.globl _rnd,_main,_square,_maze,_tune_l,_tune_h,_second_l,_second_h,_bass_l,_bass_h
	.globl line,vblank,music,shades,first,once,lines_off
; memory: two sets of lines (how far each line is moved, its shades), the list of things in front, the maze as seen (two times)
	LINES = 0xC000
	OAM = 0xC400
	WALLS = 0xC500
	STACK = 0xD000
; colours: two sets of lines, 0xD000 and 0xD800 (colour 1 low, high, colour 2 low, high, a page each); the land in two states, 0xD400 and 0xDC00
; the maze: which colours each column has, 0xD000 and 0xD100
; the quick memory
_sky_c	= 0xFFEF	; colour 0 of the scenes, low, high
_dma	= 0xFF80
_hook	= 0xFF8C	; jp, and where to
_tick	= 0xFF90
_shown	= 0xFF92
_hold	= 0xFF94
_every	= 0xFF95
_ready	= 0xFF96
_page_	= 0xFF97	; which set of lines is shown: 0xC0 or 0xC2
_x_top	= 0xFF98	; shown, next
_x_mid	= 0xFF9A	; shown, next
_bgp_top = 0xFF9C
_lcdc	= 0xFF9D	; shown, next
_line0	= 0xFF9F	; when the lines begin, minus 2
_mid	= 0xFFA0	; a line to change x once before that, or 0
_bar_at	= 0xFFA1	; low, high
_bar_t	= 0xFFA3
_send_n	= 0xFFA4	; rows of the maze still to send
_send_from = 0xFFA5	; the high byte of the place it comes from
_idle	= 0xFFA6
_song	= 0xFFA9
_bang	= 0xFFAA
_beat	= 0xFFAB
_place	= 0xFFAC
_c_sx	= 0xFFB0
_c_sz	= 0xFFB2
_c_dx	= 0xFFB4
_c_dz	= 0xFFB6
_c_ix	= 0xFFB8
_c_iz	= 0xFFB9
_c_cell	= 0xFFBA
_r_h	= 0xFFBC
_r_g	= 0xFFBE
_r_p	= 0xFFC0
_r_n	= 0xFFC1
_r_o	= 0xFFC2
_oat	= 0xFFC8
_oleft	= 0xFFC9
_p1	= 0xFFCA
_m_x	= 0xFFD8	; for many_: low and high byte, y, columns, rows, tile, how it is drawn
_m_y	= 0xFFDA
_m_c	= 0xFFDB
_m_r	= 0xFFDC
_m_t	= 0xFFDD
_m_a	= 0xFFDE
_m_d	= 0xFFDF
_d_q	= 0xFFE0	; for column: the tile of the wall, the edges, where it goes to
_d_e	= 0xFFE1
_d_h	= 0xFFE2
_d_l	= 0xFFE3	; height of its left half, of its right half
_d_m	= 0xFFE4
	.globl _d_q,_d_e,_d_h,_d_l,_d_m,_level5,_level_of
_t_p	= 0xFFE5	; for road_things: the way so far; the high bytes of tables and lines; where the land begins, how far one can see, how many
_t_row	= 0xFFE6
_t_wide	= 0xFFE7
_t_base	= 0xFFE8
_t_far	= 0xFFE9
_t_n	= 0xFFEA
t_xl	= 0xFFEB
t_c	= 0xFFEC
t_i	= 0xFFED
t_k	= 0xFFEE
	.globl _sky_c,_sizes,_t_p,_t_row,_t_wide,_t_base,_t_far,_t_n
	.globl _tick,_shown,_hold,_every,_ready,_page_,_x_top,_x_mid,_bgp_top,_lcdc,_line0,_mid,_bar_at,_bar_t,_send_n,_send_from,_idle,_song,_bang,_c_sx,_c_sz,_c_dx,_c_dz,_c_ix,_c_iz,_c_cell,_oat,_oleft,_p1,_m_x,_m_y,_m_c,_m_r,_m_t,_m_a,_r_h,_r_g,_r_p,_r_n,_r_o

	.area _CODE
	.area _HOME
	.area _DATA
	.area _HEAD (ABS)
	.org 0x40
	jp vblank
	.org 0x48
	jp _hook
	.org 0x50
	reti
	.org 0x58
	reti
	.org 0x60
	reti
	.org 0x100
	nop
	jp start

	.area _CODE
start:	di
	ld sp,#STACK
	ldh a,(0x4D)		; the processor at double speed
	rlca
	jr c,9$
	xor a
	ldh (0xFF),a
	ld a,#0x30
	ldh (0x00),a
	ld a,#1
	ldh (0x4D),a
	.db 0x10,0x00
9$:	xor a
	ldh (0x26),a
	ldh (0x42),a
	ldh (0x43),a
	ldh (0x47),a
	ldh (0xFF),a
1$:	ldh a,(0x44)
	cp #145
	jr nz,1$
	xor a
	ldh (0x40),a
	ld hl,#0xC000		; all memory to 0, not the place of the return
	ld bc,#0x1FFF
2$:	xor a
	ld (hl+),a
	dec bc
	ld a,b
	or c
	jr nz,2$
	ld a,#1
	ldh (0x4F),a
	call 13$
	xor a
	ldh (0x4F),a
	ld hl,#14$
	push hl
13$:	ld hl,#0x8000
	ld bc,#0x2000
3$:	xor a
	ld (hl+),a
	dec bc
	ld a,b
	or c
	jr nz,3$
	ret
14$:	ld c,#0x80
	ld b,#0x7F
4$:	ldh (c),a
	inc c
	dec b
	jr nz,4$
	ld hl,#dma_
	ld c,#0x80
	ld b,#10
5$:	ld a,(hl+)
	ldh (c),a
	inc c
	dec b
	jr nz,5$
	ld a,#0xC3
	ldh (_hook),a
	ld a,#0xC0
	ldh (_page_),a
	ld a,#OAM>>8
	call _dma
	ld a,#0x80		; sound on
	ldh (0x26),a
	ld a,#0x66
	ldh (0x24),a
	ld a,#0xFF
	ldh (0x25),a
	ld hl,#wave_
	ld c,#0x30
	ld b,#16
6$:	ld a,(hl+)
	ldh (c),a
	inc c
	dec b
	jr nz,6$
	ld a,#7			; the strip at the bottom
	ldh (0x4B),a
	ld a,#136
	ldh (0x4A),a
	ld a,#200
	ldh (_line0),a
	ld a,#0x81
	ldh (_lcdc),a
	ldh (_lcdc+1),a
	ldh (0x40),a
	call lines_off
	ld a,#3
	ldh (0xFF),a
	ei
	call _main
7$:	jr 7$
wave_:	.db 0x01,0x23,0x45,0x67,0x89,0xAB,0xCD,0xEF,0xFE,0xDC,0xBA,0x98,0x76,0x54,0x32,0x10
dma_:	ldh (0x46),a
	ld a,#40
8$:	dec a
	jr nz,8$
	ret

; ---- a line has ended: how far the next one is moved, and its colours 1 and 2. The colours can be set until the line after it begins to be drawn
line:	push af
	push hl
	ldh a,(0x44)
	ld l,a
	ldh a,(_page_)
	ld h,a
	ld a,(hl)
	ldh (0x43),a
	ld a,h			; 0xC0, 0xC2: 0xD0, 0xD8
	add a
	add a
	add #0xD0
	ld h,a
	ld a,#0x82
	ldh (0x68),a
	ld a,(hl)
	ldh (0x69),a
	inc h
	ld a,(hl)
	ldh (0x69),a
	inc h
	ld a,(hl)
	ldh (0x69),a
	inc h
	ld a,(hl)
	ldh (0x69),a
	pop hl
	pop af
	reti
; ---- the first of these lines comes soon
first:	push af
	ld a,#<line
	ldh (_hook+1),a
	ld a,#>line
	ldh (_hook+2),a
	ld a,#0x08
	ldh (0x41),a
	ldh a,(0x0F)		; writing there can ask for the interrupt once too often
	and #0xFD
	ldh (0x0F),a
	pop af
	reti
; ---- x changes once
once:	push af
1$:	ldh a,(0x41)
	and #3
	jr nz,1$
	ldh a,(_x_mid)
	ldh (0x43),a
	ldh a,(_line0)
	ldh (0x45),a
	ld a,#<first
	ldh (_hook+1),a
	ld a,#>first
	ldh (_hook+2),a
	pop af
	reti
lines_off:
	ld a,#0x40
	ldh (0x41),a
	ldh a,(_mid)
	or a
	jr z,1$
	ldh (0x45),a
	ld a,#<once
	ldh (_hook+1),a
	ld a,#>once
	jr 2$
1$:	ldh a,(_line0)
	ldh (0x45),a
	ld a,#<first
	ldh (_hook+1),a
	ld a,#>first
2$:	ldh (_hook+2),a
	ldh a,(0x0F)
	and #0xFD
	ldh (0x0F),a
	ret

vblank:	push af
	push hl
	push de
	push bc
	ldh a,(_send_n)		; the maze, up to 6 rows each time; the lower half is the upper one upside down
	or a
	jp z,3$
	ld b,a			; 16 to 1
	ld c,#6
	cpl
	add #18			; the row in the map: 17 - n
	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ldh a,(_lcdc)
	and #8
	ld a,#0x9C
	jr z,1$
	ld a,#0x98
1$:	add h
	ld h,a
2$:	ldh a,(_send_from)
	ldh (0x51),a
	ld a,b			; from row 16-n, or n-1 in the lower half
	ld e,#32
	dec a
	cp #8
	jr c,4$
	ld e,#0
	cpl
	add #16
4$:	swap a
	add a
	ldh (0x52),a
	ld a,h
	ldh (0x53),a
	ld a,l
	ldh (0x54),a
	ld a,#1			; 32 bytes, the processor waits for them
	ldh (0x55),a
	ldh (0x4F),a
	ldh a,(_send_from)
	add #0x0B		; 0xC5, 0xC6: 0xD0, 0xD1
	ldh (0x51),a
	ld a,e
	ldh (0x52),a
	ld a,h
	ldh (0x53),a
	ld a,l
	ldh (0x54),a
	ld a,#1
	ldh (0x55),a
	dec a
	ldh (0x4F),a
	ld a,l
	add #32
	ld l,a
	jr nc,5$
	inc h
5$:	dec b
	jr z,6$
	dec c
	jr nz,2$
6$:	ld a,b
	ldh (_send_n),a
3$:	ld hl,#_hold
	ld a,(hl)
	or a
	jr z,7$
	dec (hl)
	jr nz,9$
7$:	ldh a,(_ready)
	or a
	jr z,9$
	ldh a,(_send_n)
	or a
	jr nz,9$
	ldh (_ready),a		; the new picture
	ldh a,(_every)
	ldh (_hold),a
	ld a,#OAM>>8
	call _dma
	ldh a,(_tick)
	ldh (_shown),a
	ldh a,(_tick+1)
	ldh (_shown+1),a
	ldh a,(_x_top+1)
	ldh (_x_top),a
	ldh a,(_x_mid+1)
	ldh (_x_mid),a
	ldh a,(_lcdc+1)
	ldh (_lcdc),a
	ldh a,(_page_)
	xor #2
	ldh (_page_),a
	ld hl,#_bar_at
	ld a,(hl+)
	or a
	jr z,9$
	ld h,(hl)
	ld l,a
	ldh a,(_bar_t)
	ld (hl),a
9$:	ldh a,(_lcdc)
	ldh (0x40),a
	ldh a,(_x_top)
	ldh (0x43),a
	ldh a,(_bgp_top)	; 0: no colours change
	or a
	jr z,11$
	ld a,#0x80
	ldh (0x68),a
	ldh a,(_sky_c)
	ldh (0x69),a
	ldh a,(_sky_c+1)
	ldh (0x69),a
11$:	call lines_off
	ld hl,#_tick
	inc (hl)
	jr nz,10$
	inc hl
	inc (hl)
10$:	call music
	pop bc
	pop de
	pop hl
	pop af
	reti

; ---- a tune of 32 notes, a note every 8 pictures, and noises
music:	ldh a,(_bang)
	or a
	jr z,1$
	ld e,a
	xor a
	ldh (_bang),a
	ld d,a
	ld hl,#bangs-1
	add hl,de
	ld a,(hl)
	ldh (0x22),a
	ld a,#0xA2
	ldh (0x21),a
	ld a,#0x80
	ldh (0x23),a
1$:	ldh a,(_song)
	or a
	jr nz,2$
	ldh (0x12),a		; quiet
	ldh (0x17),a
	ldh (0x1A),a
	ldh (_beat),a
	ldh (_place),a
	ret
2$:	ld hl,#_beat
	inc (hl)
	ld a,(hl)
	and #7
	dec a
	ret nz
	ldh a,(_place)
	ld e,a
	inc a
	and #31
	ldh (_place),a
	ld d,#0
	ld hl,#_tune_l
	add hl,de
	ld a,#0x80
	ldh (0x11),a
	ld a,#0x93
	ldh (0x12),a
	ld a,(hl)
	ldh (0x13),a
	ld hl,#_tune_h
	add hl,de
	ld a,(hl)
	ldh (0x14),a
	bit 0,e
	jr nz,3$
	ld a,#0x40
	ldh (0x16),a
	ld a,#0x63
	ldh (0x17),a
	ld hl,#_second_l
	add hl,de
	ld a,(hl)
	ldh (0x18),a
	ld hl,#_second_h
	add hl,de
	ld a,(hl)
	ldh (0x19),a
	xor a
	ldh (0x1A),a
	ld a,#0x80
	ldh (0x1A),a
	ld a,#0x20
	ldh (0x1C),a
	ld hl,#_bass_l
	add hl,de
	ld a,(hl)
	ldh (0x1D),a
	ld hl,#_bass_h
	add hl,de
	ld a,(hl)
	ldh (0x1E),a
3$:	ldh a,(_song)		; drums
	cp #2
	ret nz
	bit 0,e
	ret nz
	ld a,#0x71
	ldh (0x21),a
	bit 1,e
	ld a,#0x54
	jr z,4$
	ld a,#0x21
4$:	ldh (0x22),a
	ld a,#0x80
	ldh (0x23),a
	ret
bangs:	.db 0x43,0x35,0x24,0x52

; ---- called from main.c
; void wait_(void) : until the last picture is taken; counts how long, 16 cycles a turn
_wait_:: nop
2$:	ldh a,(_ready)
	or a
	ret z
	ld hl,#_idle
	inc (hl)
	jr nz,1$
	inc hl
	inc (hl)
	jr nz,2$
	inc hl
	inc (hl)
	jr 2$
1$:	nop
	nop
	jr 2$
; unsigned mulw(unsigned char a, unsigned char b) : a product is the difference of two squares
_mulh::	call _mulw
	ld a,b
	ret
_mulw::	ld d,a
	sub e
	jr nc,1$
	cpl
	inc a
1$:	ld c,a
	ld a,d
	add e
	ld l,a
	ld a,#0
	adc #>_square
	ld h,a
	ld a,(hl)
	inc h
	inc h
	ld d,(hl)
	ld l,c
	ld h,#>_square
	sub (hl)
	ld c,a
	inc h
	inc h
	ld a,d
	sbc (hl)
	ld b,a
	ret
; void copy8(const u8* from, u8* to) : eight bytes to the memory of the picture while the picture goes on
_copy8:: di
1$:	ldh a,(0x41)
	and #3
	cp #3
	jr nz,1$
2$:	ldh a,(0x41)
	and #3
	jr nz,2$
	ld h,b
	ld l,c
	.rept 8
	ld a,(de)
	inc de
	ld (hl+),a
	.endm
	ei
	ret
; unsigned char ray(void) : from square to square of the maze until there is a wall; 0 or 1: which side of it
_ray::	ld hl,#_c_sx
	ld a,(hl+)
	ld c,a
	ld a,(hl+)
	ld b,a
	ld a,(hl+)
	ld e,a
	ld d,(hl)
	ldh a,(_c_cell)
	ld l,a
	ld h,#>_maze
1$:	ld a,c
	sub e
	ld a,b
	sbc d
	jr nc,2$
	ldh a,(_c_ix)
	add l
	ld l,a
	ld a,(hl)
	or a
	jr nz,8$
	ldh a,(_c_dx)
	add c
	ld c,a
	ldh a,(_c_dx+1)
	adc b
	ld b,a
	jr 1$
2$:	ldh a,(_c_iz)
	add l
	ld l,a
	ld a,(hl)
	or a
	jr nz,9$
	ldh a,(_c_dz)
	add e
	ld e,a
	ldh a,(_c_dz+1)
	adc d
	ld d,a
	jr 1$
9$:	ld a,#1
	jr 7$
8$:	xor a
7$:	ld h,a
	ld a,l			; the square of the wall
	ldh (0xF1),a
	ld a,h
	ld hl,#_c_sx
	ld (hl),c
	inc l
	ld (hl),b
	inc l
	ld (hl),e
	inc l
	ld (hl),d
	ret
; void part_x(unsigned char f) : c_sx = c_dx * f / 256
_part_x:: ld b,a
	push bc
	ld e,a
	ldh a,(_c_dx)
	call _mulw
	ld a,b
	ldh (_c_sx),a
	pop bc
	ld e,b
	ldh a,(_c_dx+1)
	call _mulw
	ldh a,(_c_sx)
	add c
	ldh (_c_sx),a
	ld a,#0
	adc b
	ldh (_c_sx+1),a
	ret
_part_z:: ld b,a
	push bc
	ld e,a
	ldh a,(_c_dz)
	call _mulw
	ld a,b
	ldh (_c_sz),a
	pop bc
	ld e,b
	ldh a,(_c_dz+1)
	call _mulw
	ldh a,(_c_sz)
	add c
	ldh (_c_sz),a
	ld a,#0
	adc b
	ldh (_c_sz+1),a
	ret
; void many_(void) : columns by rows pieces of 8 by 16 for the list of things in front, only the ones that can be seen
_many_::
	ldh a,(_m_c)
	ld b,a
	add a
	ld c,a			; what a row has in tiles
	ldh a,(_m_r)
	dec a
	ld a,b
	jr z,1$
	add a
1$:	ld b,a
	ldh a,(_oleft)
	cp b
	ret c			; not enough left
	ldh a,(_m_a)
	bit 5,a
	ld a,#2
	jr z,2$
	ldh a,(_m_t)		; turned: from the right to the left
	add c
	sub #2
	ldh (_m_t),a
	ld a,#0xFE
2$:	ldh (_m_d),a
	ldh a,(_m_x)
	add #8
	ldh (_m_x),a
	ldh a,(_m_y)
	add #16
	ld b,a
	ldh a,(_oat)
	ld e,a
	ld d,#OAM>>8
3$:	ldh a,(_m_x)
	ld c,a
	ldh a,(_m_t)
	ld l,a
	ldh a,(_m_c)
	ld h,a
4$:	ld a,c
	cp #168
	jr nc,5$
	ld a,b
	ld (de),a
	inc e
	ld a,c
	ld (de),a
	inc e
	ld a,l
	ld (de),a
	inc e
	ldh a,(_m_a)
	ld (de),a
	inc e
	ld a,e
	cp #160
	jr nz,5$
	ld e,#0
5$:	ld a,c
	add #8
	ld c,a
	ldh a,(_m_d)
	add l
	ld l,a
	dec h
	jr nz,4$
	ldh a,(_m_r)
	dec a
	jr z,6$
	ldh (_m_r),a
	ld a,b
	add #16
	ld b,a
	ldh a,(_m_c)
	add a
	ld c,a
	ldh a,(_m_t)
	add c
	ldh (_m_t),a
	jr 3$
6$:	ldh a,(_oat)		; how many it were
	ld b,a
	ld a,e
	ldh (_oat),a
	sub b
	jr nc,7$
	add #160
7$:	rrca
	rrca
	ld b,a
	ldh a,(_oleft)
	sub b
	ldh (_oleft),a
	ret
; void column(u8 place) : 8 tiles from the edge of the picture to the middle
	.macro onetile far,odd,?wall_,?far_,?put_
	ld a,(de)
	inc de
	ld c,a
	ld a,(hl+)
	push hl
	add c
	jr z,far_
	cp #24
	jr z,wall_
	ld c,a
	ldh a,(_d_e)
	add c
	jr put_
far_:	ld a,#far
	jr put_
wall_:	ldh a,(_d_q)
	.if odd
	add #16
	.endif
put_:	ld c,a
	ldh a,(_d_h)
	ld h,a
	ld l,b
	ld (hl),c
	pop hl
	ld a,b
	add #32
	ld b,a
	.endm
_column::
	push af
	ldh a,(_d_m)
	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	ld de,#_level_of
	add hl,de
	ld d,h
	ld e,l
	ldh a,(_d_l)
	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	ld bc,#_level5
	add hl,bc
	pop bc
	onetile 2,0
	onetile 2,1
	onetile 2,0
	onetile 1,1
	onetile 1,0
	onetile 1,1
	onetile 1,0
	onetile 0,1
	ret
; void things_end(void) : the rest of the list is not to be seen
_things_end::
	ldh a,(_oleft)
	or a
	ret z
	ld c,a
	ldh a,(_oat)
	ld l,a
	ld h,#OAM>>8
	ld b,#0
	ld de,#4
1$:	ld (hl),b
	add hl,de
	ld a,l
	cp #160
	jr nz,2$
	ld l,b
2$:	dec c
	jr nz,1$
	ret
; void road_things(void) : cars and trees at their places, the near ones first. xx, yy, kind are 32 bytes each from 0xC700 on
	WHO = 0xC700
	HEAD = WALLS
	NEXT = WALLS + 0x100
_road_things::
	ldh a,(_page_)
	xor #2
	ldh (t_xl),a
	ld hl,#HEAD
	ld a,#0xFF
	.rept 8
	ld (hl+),a
	.endm
	ldh a,(_t_n)
	ld c,a
1$:	dec c			; sorted by distance into eight lists
	ld a,c
	add #0x20
	ld l,a
	ld h,#WHO>>8
	ldh a,(_t_p)
	ld b,a
	ld a,(hl)
	sub b
	cp #5
	jr c,2$
	ld b,a
	ldh a,(_t_far)
	cp b
	jr c,2$
	ld a,b
	swap a
	rrca
	and #7
	ld l,a
	ld h,#HEAD>>8
	ld b,(hl)
	ld (hl),c
	inc h
	ld l,c
	ld (hl),b
2$:	ld a,c
	or a
	jr nz,1$
	ldh (t_k),a
3$:	ldh a,(t_k)
	ld l,a
	ld h,#HEAD>>8
	ld a,(hl)
4$:	cp #0xFF
	jp z,9$
	ldh (t_i),a
	add #0x20
	ld l,a
	ld h,#WHO>>8
	ldh a,(_t_p)
	ld b,a
	ld a,(hl)
	sub b
	ld e,a
	ldh a,(_t_row)
	ld d,a
	ldh a,(_t_base)
	ld b,a
	ld a,(de)
	add b
	ldh (_m_y),a		; the foot
	ld l,a
	dec l
	ldh a,(t_xl)
	ld h,a
	ld a,#128		; where the middle of the road is
	sub (hl)
	ldh (t_c),a
	ldh a,(_t_wide)
	ld d,a
	ld a,(de)
	ld e,a
	ld hl,#_sizes
	cp #76
	jr nc,5$
	ld l,#<(_sizes+8)
	cp #55
	jr nc,5$
	ld l,#<(_sizes+16)
	cp #37
	jr nc,5$
	ld l,#<(_sizes+24)
	cp #27
	jr nc,5$
	ld l,#<(_sizes+32)
	cp #16
	jr nc,5$
	ld l,#<(_sizes+40)
5$:	push hl
	ldh a,(t_i)
	ld l,a
	ld h,#WHO>>8
	ld a,(hl)
	bit 7,a
	jr z,6$
	cpl
	inc a
	call _mulw
	call by64
	ld b,a
	ldh a,(t_c)
	add #15
	cp b
	jr c,8$
	sub #15
	sub b
	jr 7$
6$:	call _mulw
	call by64
	ld b,a
	ldh a,(t_c)
	ld c,a
	ld a,#175
	sub c
	cp b
	jr c,8$
	ld a,c
	add b
7$:	pop hl
	ld b,a
	ld a,(hl+)
	ldh (_m_c),a
	ld a,b
	sub (hl)
	inc hl
	ldh (_m_x),a
	ld a,(hl+)
	ldh (_m_r),a
	ldh a,(_m_y)
	sub (hl)
	inc hl
	ldh (_m_y),a
	ld b,(hl)
	ldh a,(t_i)
	ld c,a
	add #0x40
	ld l,a
	ld h,#WHO>>8
	ld a,(hl)
	or a
	ld a,b
	jr z,10$
	add #40			; a tree
	ldh (_m_t),a
	ld a,c			; trees: colours 4 and 5, half of them turned
	and #2
	swap a
	ld b,a
	ld a,c
	rrca
	and #1
	add #4
	or b
	jr 11$
10$:	ldh (_m_t),a
	ld a,c			; cars: colours 1 to 3
	and #3
	jr nz,11$
	ld a,#2
11$:	ldh (_m_a),a
	call _many_
	jr 12$
8$:	pop hl
12$:	ldh a,(t_i)
	ld l,a
	ld h,#NEXT>>8
	ld a,(hl)
	jp 4$
9$:	ld hl,#t_k
	inc (hl)
	bit 3,(hl)
	jp z,3$
	ret
by64:	ld a,c			; bc / 64
	rlca
	rlca
	and #3
	ld c,a
	ld a,b
	add a
	add a
	or c
	ret
; void crowd_move(void) : figures jump on their floors, change their way when two meet. t_n of them, t_p: speed in eighths of a point, t_row: how far away the other one is in the list, t_far: how many others to look at
	XX = 0x00
	YY = 0x20
	FLOOR = 0x40
	VX = 0x60
	VY = 0x80
	TIMER = 0xA0
	HIT = 0xC0
	.macro item what
	ld a,c
	add #what
	ld l,a
	.endm
_crowd_move::
	ld c,#0
	ld h,#WHO>>8
1$:	item VX
	ld b,(hl)
	ld l,c
	ld a,(hl)
	add b
	ld (hl),a
	ldh (t_c),a
	item VY
	ld a,(hl)
	bit 7,a
	jr nz,2$
	cp #60
	jr nc,3$
2$:	add #2
	ld (hl),a
3$:	ld b,a
	ldh a,(_t_p)
	add b
	sra a
	sra a
	sra a
	ld b,a
	item YY
	ld a,(hl)
	add b
	ld d,a
	item FLOOR
	ld a,(hl)
	cp d
	jr nc,4$
	ld a,d
	cp #200
	jr nc,4$
	ld d,(hl)
	push bc
	push de
	push hl
	call _rnd
	pop hl
	pop de
	pop bc
	and #15
	add #14
	cpl
	inc a
	ld b,a
	item VY
	ld (hl),b
4$:	item YY
	ld (hl),d
	item TIMER
	inc (hl)
	item HIT
	ld a,(hl)
	or a
	jr z,5$
	dec (hl)
	jr 9$
5$:	ldh a,(_t_n)
	ld b,a
	ldh a,(_t_row)
	add c
6$:	cp b
	jr c,7$
	sub b
	jr 6$
7$:	ld b,a			; the other one
	ldh a,(_t_far)
	ld e,a
8$:	ld a,b
	cp c
	jr z,10$
	add #HIT
	ld l,a
	ld a,(hl)
	or a
	jr nz,10$
	ld l,b
	ldh a,(t_c)
	cpl
	add #13
	add (hl)
	cp #24
	jr nc,10$
	ld a,b
	add #YY
	ld l,a
	ld a,(hl)
	sub d
	add #12
	cp #24
	jr nc,10$
	item HIT
	ld (hl),#15
	ld a,b
	add #HIT
	ld l,a
	ld (hl),#15
	item VX
	ld d,(hl)
	ld a,b
	add #VX
	ld e,l
	ld l,a
	ld a,(hl)
	ld (hl),d
	ld l,e
	ld (hl),a
	ld a,b
	and #7
	jr nz,9$
	ld a,#3
	ldh (_bang),a
	jr 9$
10$:	inc b
	ldh a,(_t_n)
	cp b
	jr nz,11$
	ld b,#0
11$:	dec e
	jr nz,8$
9$:	inc c
	ldh a,(_t_n)
	cp c
	jp nz,1$
	ret
; void snow(unsigned char n) : flakes, x from 0xC500 on and y from 0xC600 on; 1 to 4 points to the left each time, down every second time
_snow::	ldh (_m_c),a
	ldh a,(_oleft)
	ld b,a
	or a
	ret z
	ldh a,(_oat)
	ld e,a
	ld d,#OAM>>8
	ld c,#0
1$:	ld l,c
	ld h,#WALLS>>8
	ld a,c
	and #3
	inc a
	ldh (_m_d),a
	cpl
	inc a
	add (hl)
	ld (hl),a
	cp #160
	jr c,2$
	inc h			; not to be seen: it falls all the same
	jr 3$
2$:	add #8
	inc e
	ld (de),a
	dec e
	inc h
3$:	ldh a,(_p1)
	add c
	rrca
	ld a,(hl)
	jr nc,4$
	ldh a,(_m_d)
	add (hl)
	cp #125
	jr c,4$
	xor a
4$:	ld (hl),a
	add #16
	ld (de),a
	dec h
	ld a,(hl)
	cp #160
	jr nc,5$
	inc e
	inc e
	ld a,#104		; FLAKE
	ld (de),a
	inc e
	ld a,#6			; white
	ld (de),a
	inc e
	ld a,e
	cp #160
	jr nz,6$
	ld e,#0
6$:	dec b
	jr z,7$
5$:	inc c
	ldh a,(_m_c)
	cp c
	jr nz,1$
7$:	ld a,e
	ldh (_oat),a
	ld a,b
	ldh (_oleft),a
	ret
; void land_lines(const u8* deep) : r_n lines, the last one is 135; x starts with r_h and grows by r_g. Entry n is for line n + 1
_land_lines::
	push de
	ldh a,(_r_n)
	cpl
	add #136		; 135 - n
	ld c,a
	ldh a,(_page_)
	xor #2
	ld b,a
	push bc
	ld hl,#_r_h
	ld a,(hl+)
	ld e,a
	ld a,(hl+)
	ld d,a
	ld a,(hl+)
	ld h,(hl)
	ld l,a
	push hl
	ld h,d
	ld l,e
	pop de
1$:	.rept 4
	ld a,h
	ld (bc),a
	inc c
	add hl,de
	.endm
	ld a,c
	cp #135
	jr c,1$
	pop bc
	pop hl
	jr shades
; the colours of each line: one of two states of the land, that change places every 16 steps of the way
shades:	ld a,b			; 0xC0, 0xC2: 0xD0, 0xD8
	add a
	add a
	add #0xD0
	ld b,a
	ld d,h			; the distances
	ld e,l
2$:	ld a,(de)
	inc de
	ld l,a
	ldh a,(_r_p)
	add l
	ld h,#0xD4
	and #16
	jr z,3$
	ld h,#0xDC
3$:	ld l,c
	ld a,(hl)
	ld (bc),a
	inc h
	inc b
	ld a,(hl)
	ld (bc),a
	inc h
	inc b
	ld a,(hl)
	ld (bc),a
	inc h
	inc b
	ld a,(hl)
	ld (bc),a
	dec b
	dec b
	dec b
	inc c
	ld a,c
	cp #135
	jr nz,2$
	ret
; void road_lines(const u8* deep) : from near to far; the bend adds up twice. r_h: 0, r_g: the bend
_road_lines::
	push de
	ldh a,(_page_)
	xor #2
	ld b,a
	ld c,#134
	ldh a,(_r_n)
	srl a
	srl a
	ldh (_r_h+1),a		; counts fours of lines
	ldh a,(_r_g)
	ld e,a
	ldh a,(_r_g+1)
	ld d,a
	push de			; the bend, on the stack; de: how much x grows
	ld de,#0
	ld hl,#0x3080		; x = 48.5
3$:	.rept 4
	ld a,h
	ld (bc),a
	dec c
	add hl,de
	.endm
	push hl
	ldhl sp,#2
	ld a,(hl+)
	add e
	ld e,a
	ld a,(hl)
	adc d
	ld d,a
	pop hl
	ldh a,(_r_h+1)
	dec a
	ldh (_r_h+1),a
	jr nz,3$
	pop de
	inc c
	pop hl
	jp shades
; void pal8(const u8* from, u8 at) : one set of colours, 8 bytes; at: 0x80 + 8 * set, for things in front with bit 6
_pal8::	ld h,d
	ld l,e
	ld c,#0x68
	bit 6,a
	jr z,1$
	ld c,#0x6A
1$:	and #0xBF
	ld b,a
	di
2$:	ldh a,(0x41)
	and #3
	cp #3
	jr nz,2$
3$:	ldh a,(0x41)
	and #3
	jr nz,3$
	ld a,b
	ldh (c),a
	inc c
	.rept 8
	ld a,(hl+)
	ldh (c),a
	.endm
	ei
	ret
; void fill_x(u8* to, u8 v) : v for the lines from there to line m_c (without)
_fill_x::
	ld l,a
	ldh a,(_m_c)
	sub e
	ret z
	ld b,a
	ld a,l
	ld h,d
	ld l,e
4$:	ld (hl+),a
	dec b
	jr nz,4$
	ret
