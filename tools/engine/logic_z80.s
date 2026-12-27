; logic_z80.s : the slow parts of logic.h for every console with a Z80 (Master System, ColecoVision, SG-1000, MSX, Spectrum, CPC ...). Same numbers as the C code, about 6 times as fast. Build with -DMOVE -DPULL
	.module logic
	.globl _sparks_move,_pull,_springs,_xl,_xh,_yl,_yh,_vxl,_vxh,_vyl,_vyh,_life,_fall_,_bounce_,_rs,_sp,_sv,_at_
NB	= 10
	.area _DATA
_xl::	.ds NB
_xh::	.ds NB
_yl::	.ds NB
_yh::	.ds NB
_vxl::	.ds NB
_vxh::	.ds NB
_vyl::	.ds NB
_vyh::	.ds NB
_life::	.ds NB
_fall_::	.ds 1
_bounce_::	.ds 1
_rs::	.ds 2
_sp::	.ds 48
_sv::	.ds 48
_at_::	.ds 1
fall16:	.ds 2
	.area _CODE
_sparks_move::
	push ix
	ld a,(_fall_)
	ld l,a
	rla
	sbc a,a
	ld h,a
	ld (fall16),hl
	ld ix,#_xl+NB-1
	ld b,#NB
1$:	ld a,80(ix)
	or a
	jr z,9$
	dec 80(ix)
	ld l,0(ix)
	ld h,10(ix)
	ld e,40(ix)
	ld d,50(ix)
	add hl,de
	ld 0(ix),l
	ld 10(ix),h
	ld a,h
	cp #159
	jr c,2$
	ld 80(ix),#0
2$:	ld l,20(ix)
	ld h,30(ix)
	ld e,60(ix)
	ld d,70(ix)
	add hl,de
	ld 20(ix),l
	ld 30(ix),h
	ld a,h
	ld hl,(fall16)
	add hl,de
	cp #215
	jr c,8$
	ld a,(_bounce_)
	or a
	jr z,7$
	bit 7,h
	jr nz,7$
	srl h
	rr l
	xor a
	sub l
	ld l,a
	sbc a,a
	sub h
	ld h,a
	jr 8$
7$:	ld 80(ix),#0
8$:	ld 60(ix),l
	ld 70(ix),h
9$:	dec ix
	djnz 1$
	pop ix
	ret
; the spark at_ is pushed away by all others that are near
_pull::
	push ix
	ld ix,#_xl
	ld a,(_at_)
	ld e,a
	ld d,#0
	add ix,de
	ld a,10(ix)
	ld (px),a
	ld a,30(ix)
	ld (py),a
	push ix
	ld ix,#_xl
	ld hl,#0
	exx
	ld hl,#0
	exx
	ld bc,#NB*256
1$:	ld a,(_at_)
	cp c
	jr z,4$
	ld a,80(ix)
	or a
	jr z,4$
	ld a,(px)
	ld e,a
	ld a,10(ix)
	sub e
	ld e,a
	add a,#20
	cp #41
	jr nc,4$
	ld a,e
	rla
	sbc a,a
	ld d,a
	or a
	sbc hl,de
	ld a,(py)
	ld e,a
	ld a,30(ix)
	sub e
	ld e,a
	add a,#40
	cp #81
	jr nc,4$
	ld a,e
	exx
	ld e,a
	rla
	sbc a,a
	ld d,a
	or a
	sbc hl,de
	exx
4$:	inc ix
	inc c
	djnz 1$
	pop ix
	ld e,40(ix)
	ld d,50(ix)
	add hl,de
	ld 40(ix),l
	ld 50(ix),h
	exx
	ld e,60(ix)
	ld d,70(ix)
	add hl,de
	ld 60(ix),l
	ld 70(ix),h
	exx
	pop ix
	ret
; six springs from at_ on
_springs::
	push ix
	ld a,(_at_)
	add a,a
	ld e,a
	ld d,#0
	ld ix,#_sp
	add ix,de
	ld b,#6
1$:	push bc
	ld e,0(ix)	; de: place
	ld d,1(ix)
	ld l,48(ix)	; hl: speed
	ld h,49(ix)
	ld c,l		; bc: speed/16
	ld b,h
	sra b
	rr c
	sra b
	rr c
	sra b
	rr c
	sra b
	rr c
	or a
	sbc hl,bc
	ld c,e		; bc: place/64
	ld b,d
	sla c
	rl b
	sbc a,a
	sla c
	rl b
	rla
	ld c,b
	ld b,a
	or a
	sbc hl,bc
	push hl		; the one before; before the first comes the last
	push ix
	pop hl
	ld bc,#_sp
	or a
	sbc hl,bc
	jr nz,2$
	ld bc,(_sp+46)
	jr 3$
2$:	ld c,-2(ix)
	ld b,-1(ix)
3$:	ex de,hl
	or a
	sbc hl,bc	; hl: how far apart
	ex de,hl
	pop hl
	ld a,d
	or a
	jr z,4$
	inc a
	jr nz,6$
	bit 7,e		; below 0
	jr z,6$
	ld a,e
	cp #0x80
	jr z,6$		; exactly -128
	ld bc,#-24
	jr 5$
4$:	bit 7,e
	jr nz,6$
	ld bc,#24
5$:	add hl,bc
6$:	push hl		; a random number: rs^=rs<<7; rs^=rs>>9; rs^=rs<<8
	ld hl,(_rs)
	ld a,h
	rra
	ld a,l
	rra
	ld c,a
	ld a,#0
	rra
	xor l
	ld l,a
	ld a,c
	xor h
	ld h,a		; rs<<7 done
	ld a,h
	srl a
	xor l
	ld l,a		; rs>>9 done
	xor h
	ld h,a		; rs<<8 done
	ld (_rs),hl
	ld a,l
	and #15
	sub #8
	ld c,a
	rla
	sbc a,a
	ld b,a
	pop hl
	add hl,bc
	ld 48(ix),l
	ld 49(ix),h
	ld c,0(ix)
	ld b,1(ix)
	add hl,bc
	ld 0(ix),l
	ld 1(ix),h
	inc ix
	inc ix
	pop bc
	dec b
	jp nz,1$
	pop ix
	ret
	.area _DATA
px:	.ds 1
py:	.ds 1
