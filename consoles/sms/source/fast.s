; fast.s : what the scenes need quickly
	.globl _s_rec,_s_info,_s_n,_xn,_yp,_strips,_vram,_v_src,_v_dst,_v_n,_hide,_dots
; void vram(void) : v_n bytes from v_src to the picture memory at v_dst (with the two top bits)
_vram::	ld hl,(_v_dst)
	di
	ld a,l
	out (0xBF),a
	ld a,h
	out (0xBF),a
	ei
	ld hl,(_v_src)
	ld de,(_v_n)
	ld c,#0xBE
	ld b,e
	ld a,e
	or a
	jr z,1$
	inc d
1$:	otir
	dec d
	jr nz,1$
	ret
; void strips(void) : s_n rows of a figure, 3 bytes each (x, y, which of its 8 squares are there), into the list of things in front
_strips::
	ld a,(_s_n)
	or a
	ret z
	push ix
	ld ix,(_yp)
	ld hl,(_s_rec)
	ld de,(_s_info)
1$:	push af
	ld c,(hl)
	inc hl
	ld a,(hl)
	inc hl
	ld b,(hl)
	inc hl
	push hl
	ld h,a
	ld a,(de)
	inc de
	inc de
	push de
	ld e,a
	ld d,h
	ld hl,(_xn)
	ld a,b
	or a
	jr z,4$
2$:	sla b
	jr nc,3$
	ld a,l
	or a
	jr z,4$
	ld (hl),c
	inc hl
	ld (hl),e
	inc l
	ld 0(ix),d
	inc ix
3$:	ld a,c
	add a,#8
	ld c,a
	inc e
	inc e
	ld a,b
	or a
	jr nz,2$
4$:	ld (_xn),hl
	pop de
	pop hl
	pop af
	dec a
	jr nz,1$
	ld (_yp),ix
	pop ix
	ret
; void hide(void) : the end of the list
_hide::	ld hl,(_yp)
	ld a,l
	cp #64
	ret nc
	ld (hl),#0xD0
	ret
; The dust stands at DG, 10 bytes a grain: life, speed across (2), x (2), speed down (2), y (2), nothing. All in one page
DG=0xDA00
	.globl _dmove,_dpush,_d_fall,_d_floor,_d_gap,_d_n
; void dmove(void) : every grain flies on, falls, and jumps up again from the ground
_dmove:: push ix
	ld a,(_d_n)
	.db 0xDD
	ld l,a			; IXL counts
	ld a,(_d_floor)
	.db 0xDD
	ld h,a
	ld de,(_d_fall)
	ld hl,#DG
1$:	ld a,(hl)
	or a
	jr z,8$
	dec (hl)
	inc l
	ld c,(hl)
	inc l
	ld b,(hl)
	inc l
	ld a,(hl)
	add a,c
	ld (hl),a
	inc l
	ld a,(hl)
	adc a,b
	ld (hl),a
	inc l
	cp #248
	jr nc,7$
	ld a,(hl)
	add a,e
	ld (hl),a
	ld c,a
	inc l
	ld a,(hl)
	adc a,d
	ld (hl),a
	ld b,a
	inc l
	ld a,(hl)
	add a,c
	ld (hl),a
	inc l
	ld a,(hl)
	adc a,b
	ld (hl),a
	.db 0xDD
	cp h			; IXH is the ground
	jr c,2$
	.db 0xDD
	ld a,h
	ld (hl),a		; on the ground: up again with half the speed
	sra b
	rr c
	xor a
	sub a,c
	ld c,a
	sbc a,a
	sub a,b
	dec l
	dec l
	ld (hl),a
	dec l
	ld (hl),c
	inc l
	inc l
	inc l
2$:	inc l
	inc l
3$:	.db 0xDD
	dec l
	jr nz,1$
	pop ix
	ret
7$:	ld a,l
	sub a,#5
	ld l,a
	ld (hl),#0
8$:	ld a,l
	add a,#10
	ld l,a
	jr 3$
; void dpush(void) : grains d_gap places apart in the list push each other away when they are close
_dpush:: ld a,(_d_gap)		; 1 to d_n-1
	ld b,a
	add a,a
	add a,a
	add a,b
	add a,a
	ld e,a
	ld hl,#DG
	ld d,h
	ld a,(_d_n)
	sub a,b
	ld b,a
1$:	ld a,(de)
	or a
	jr z,8$
	ld a,(hl)
	or a
	jr z,8$
	push hl
	push de
	ld a,l
	add a,#4
	ld l,a
	ld a,e
	add a,#4
	ld e,a
	ld a,(de)
	sub a,(hl)
	add a,#8
	cp #16
	jr nc,7$
	sub a,#8
	ld c,a			; how far to the right the other one is
	ld a,l
	add a,#4
	ld l,a
	ld a,e
	add a,#4
	ld e,a
	ld a,(de)
	sub a,(hl)
	add a,#8
	cp #16
	jr nc,7$
	sub a,#8
	dec l
	dec l
	dec l
	dec e
	dec e
	dec e
	call push2		; the speed down
	dec l
	dec l
	dec l
	dec l
	dec e
	dec e
	dec e
	dec e
	ld a,c
	call push2		; the speed across
7$:	pop de
	pop hl
8$:	ld a,l
	add a,#10
	ld l,a
	ld a,e
	add a,#10
	ld e,a
	djnz 1$
	ret
; a: distance. This one gets it taken off its speed (hl), the other one (de) gets it
push2:	push bc
	ld c,a
	rla
	sbc a,a
	ld b,a
	ld a,(hl)
	sub a,c
	ld (hl),a
	inc l
	ld a,(hl)
	sbc a,b
	ld (hl),a
	dec l
	ld a,(de)
	add a,c
	ld (de),a
	inc e
	ld a,(de)
	adc a,b
	ld (de),a
	dec e
	pop bc
	ret
; The springs stand at SG: place (2), speed (2). void pull(void) : p_n of them from p_at on are pulled by the one behind them and by their own weight
	.globl _pull,_p_at,_p_n,_p_kick,_seed,_rnd
_pull:: push ix
	ld a,(_p_kick)
	ld b,a
	ld a,(_p_n)
	ld c,a
	push bc
	pop ix			; IXL counts, IXH is the kick
	ld a,(_p_at)
	ld l,a
	ld h,#0xDB
1$:	ld e,(hl)
	inc l
	ld d,(hl)
	inc l
	inc l
	inc l
	inc l
	ld a,(hl)
	sub a,d
	sub a,d
	.db 0xDD
	add a,h
	ld c,a
	rla
	sbc a,a
	ld b,a
	dec l
	dec l
	dec l
	ld a,(hl)
	add a,c
	ld (hl),a
	ld c,a
	inc l
	ld a,(hl)
	adc a,b
	ld (hl),a
	ld b,a
	dec l
	dec l
	dec l
	ld a,e
	add a,c
	ld (hl),a
	inc l
	ld a,d
	adc a,b
	ld (hl),a
	inc l
	inc l
	inc l
	.db 0xDD
	dec l
	jr nz,1$
	pop ix
	ret
; u8 rnd(void)
_rnd::	ld hl,(_seed)
	ld a,h
	rra
	ld a,l
	rra
	xor a,h
	ld h,a
	ld a,l
	rra
	ld a,h
	rra
	xor a,l
	ld l,a
	xor a,h
	ld h,a
	ld (_seed),hl
	ret
; void dots(void) : the dust into the list of things in front
_dots::	ld hl,(_xn)
	ld a,l
	or a
	ret z
	ld de,#DG
	ld bc,(_yp)
	ld a,(_d_n)
1$:	push af
	ld a,(de)
	or a
	jr z,3$
	cp #60
	ld a,#184
	jr nc,2$
	ld a,#186
2$:	inc l
	jr z,4$
	ld (hl),a		; number
	dec l
	ld a,e
	add a,#4
	ld e,a
	ld a,(de)
	ld (hl),a		; x
	ld a,e
	add a,#4
	ld e,a
	ld a,(de)
	cp #0xC0
	jr nc,5$
	ld (bc),a
	inc c
	inc l
	inc l
	jr z,4$
	ld a,e
	add a,#2
	ld e,a
	pop af
	dec a
	jr nz,1$
	jr 6$
5$:	ld a,e
	sub a,#8
	ld e,a
3$:	ld a,e
	add a,#10
	ld e,a
	pop af
	dec a
	jr nz,1$
6$:	ld (_xn),hl
	ld (_yp),bc
	ret
4$:	pop af
	ld bc,#0xDC40		; the list is full
	jr 6$
	.area _DATA
_s_rec:: .ds 2
_s_info:: .ds 2
_s_n::	.ds 1
_xn::	.ds 2
_yp::	.ds 2
_v_src:: .ds 2
_v_dst:: .ds 2
_v_n::	.ds 2
_d_fall:: .ds 2
_d_floor:: .ds 1
_d_gap:: .ds 1
_d_n::	.ds 1
_p_at::	.ds 1
_p_n::	.ds 1
_p_kick:: .ds 1
_seed::	.ds 2
	.area _CODE
