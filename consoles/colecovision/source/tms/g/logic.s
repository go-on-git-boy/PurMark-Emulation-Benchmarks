; logic.s : what is the same on every console of this group (early/logic.h), written for the Z80: sparks that push each other away, 24 springs, the beat.
; Whole numbers only. Plus the sparks as figures.
	.module logic
	.globl _logic,_logic_start,_sparks,_ck,_ch,_vset,_va
NB = 5
LIFE = 0
XL = 1
XH = 2
YL = 3
YH = 4
VXL = 5
VXH = 6
VYL = 7
VYH = 8
W = 9
	.area _DATA
_ck::	.ds 2
_ch::	.ds 2
rs:	.ds 2
step:	.ds 2
part:	.ds 1
cnt:	.ds 1
turn:	.ds 1
beat:	.ds 1
shake:	.ds 1
jx:	.ds 1		; spring that comes next
left:	.ds 1
pvx:	.ds 2
pvy:	.ds 2
spk:	.ds NB*W
spr:	.ds 48		; place of 24 springs
svl:	.ds 48		; their speed
	.area _CODE
every:	.db 10,6,10,9
falls:	.db -1,9,0,14
beats:	.db 40,20,40,15
seeds:	.dw 0x1D35,0x7A4B,0xC0D7,0x5E19
; a: the part
_logic_start::
	ld (part),a
	ld hl,#seeds
	add a,a
	ld e,a
	ld d,#0
	add hl,de
	ld e,(hl)
	inc hl
	ld d,(hl)
	ld (rs),de
	ld hl,#step
	ld (hl),#0
	ld de,#step+1
	ld bc,#1
	ldir
	xor a,a
	ld (cnt),a
	ld (turn),a
	ld (beat),a
	ld (shake),a
	ld hl,#spk
	ld (hl),a
	ld de,#spk+1
	ld bc,#NB*W+96-1
	ldir
	ld hl,#spr		; places: (i-12)*200
	ld de,#-2400
	ld b,#24
1$:	ld (hl),e
	inc hl
	ld (hl),d
	inc hl
	ld a,e
	add a,#200
	ld e,a
	jr nc,2$
	inc d
2$:	djnz 1$
	ret
rnd:	ld hl,(rs)
	ld a,h
	rra
	ld a,l
	rra
	ld b,a
	ld a,#0
	rra
	xor a,l
	ld l,a
	ld a,h
	xor a,b
	ld h,a
	srl a
	xor a,l
	ld l,a
	xor a,h
	ld h,a
	ld (rs),hl
	ld a,l
	ret
; a new spark at ix
born:	call rnd
	ld d,a			; a
	call rnd
	ld e,a			; b
	ld a,(part)
	ld c,a
	cp a,#3
	ld a,#120
	jr nz,1$
	ld a,#70
1$:	ld LIFE(ix),a
	ld a,e
	and a,#63
	sub a,#32
	ld l,a
	add a,a
	sbc a,a
	ld h,a
	add hl,hl
	add hl,hl
	ld VXL(ix),l
	ld VXH(ix),h
	ld XL(ix),#0
	ld YL(ix),#0
	ld a,c
	or a,a
	jr nz,3$
	ld a,d
	cp a,#160
	jr c,2$
	sub a,#128
2$:	ld XH(ix),a
	ld a,e
	srl a
	add a,#20
	ld YH(ix),a
	ld hl,#-20
	jr 9$
3$:	dec a
	jr nz,5$
	bit 0,d
	ld a,#100
	jr z,4$
	ld a,#40
4$:	ld l,a
	ld a,e
	and a,#31
	add a,l
	ld XH(ix),a
	ld a,d
	srl a
	srl a
	add a,#120
	ld YH(ix),a
	ld a,#0x38		; -200
	sub a,d
	ld l,a
	ld h,#0xFF
	jr c,41$
	jr 9$
41$:	dec h
	jr 9$
5$:	dec a
	jr nz,6$
	ld a,d
	srl a
	add a,#30
	ld XH(ix),a
	ld a,e
	srl a
	add a,#50
	ld YH(ix),a
	ld hl,#0
	jr 9$
6$:	ld a,d
	and a,#3
	add a,a
	add a,a
	ld l,a			; times 4
	add a,a
	add a,a
	add a,a			; times 32
	add a,l
	add a,#24
	ld l,a
	ld a,e
	and a,#7
	add a,l
	ld XH(ix),a
	ld YH(ix),#176
	ld l,e
	ld h,#0
	add hl,hl
	ex de,hl
	ld hl,#-500
	or a,a
	sbc hl,de
9$:	ld VYL(ix),l
	ld VYH(ix),h
	ret
_logic::
	push ix
	ld a,(part)
	ld e,a
	ld d,#0
	ld hl,#every
	add hl,de
	ld a,(cnt)
	inc a
	ld (cnt),a
	cp a,(hl)
	jr nc,1$
	ld hl,(step)
	ld a,h
	or a,l
	jr nz,3$
1$:	xor a,a
	ld (cnt),a
	ld ix,#spk
	ld b,#NB
2$:	ld a,LIFE(ix)
	or a,a
	jr z,21$
	ld de,#W
	add ix,de
	djnz 2$
	jr 3$
21$:	call born
; move
3$:	ld ix,#spk
	ld b,#NB
4$:	ld a,LIFE(ix)
	or a,a
	jr z,8$
	dec LIFE(ix)
	ld a,XL(ix)
	add a,VXL(ix)
	ld XL(ix),a
	ld a,XH(ix)
	adc a,VXH(ix)
	ld XH(ix),a
	ld a,YL(ix)
	add a,VYL(ix)
	ld YL(ix),a
	ld a,YH(ix)
	adc a,VYH(ix)
	ld YH(ix),a
	ld a,(part)
	ld e,a
	ld d,#0
	ld hl,#falls
	add hl,de
	ld a,(hl)
	ld e,a
	add a,a
	sbc a,a
	ld d,a
	ld l,VYL(ix)
	ld h,VYH(ix)
	add hl,de
	ld a,YH(ix)
	cp a,#215
	jr c,6$
	ld a,(part)
	rra
	jr nc,5$
	bit 7,h
	jr nz,5$
	srl h
	rr l
	ex de,hl
	ld hl,#0
	or a,a
	sbc hl,de
	jr 6$
5$:	ld LIFE(ix),#0
6$:	ld VYL(ix),l
	ld VYH(ix),h
	ld a,XH(ix)
	cp a,#159
	jr c,8$
	ld LIFE(ix),#0
8$:	ld de,#W
	add ix,de
	djnz 4$
; one spark against all others
	ld hl,(step)
	ld a,h
	or a,l
	jr z,9$
	ld a,(turn)
	inc a
	cp a,#NB
	jr c,10$
9$:	xor a,a
10$:	ld (turn),a
	call spark
	ld a,LIFE(ix)
	or a,a
	jr z,15$
	ld d,XH(ix)
	ld e,YH(ix)
	ld hl,#0
	ld (pvx),hl
	ld (pvy),hl
	ld iy,#spk
	ld a,(turn)
	ld c,a
	ld b,#NB
11$:	ld a,b
	neg
	add a,#NB
	cp a,c
	jr z,13$
	ld a,LIFE(iy)
	or a,a
	jr z,13$
	ld a,XH(iy)
	sub a,d
	ld l,a
	add a,#20
	cp a,#41
	jr nc,13$
	ld a,l
	ld hl,#pvx
	call less
	ld a,YH(iy)
	sub a,e
	ld l,a
	add a,#40
	cp a,#81
	jr nc,13$
	ld a,l
	ld hl,#pvy
	call less
13$:	push de
	ld de,#W
	add iy,de
	pop de
	djnz 11$
	ld l,VXL(ix)
	ld h,VXH(ix)
	ld de,(pvx)
	add hl,de
	ld VXL(ix),l
	ld VXH(ix),h
	ld l,VYL(ix)
	ld h,VYH(ix)
	ld de,(pvy)
	add hl,de
	ld VYL(ix),l
	ld VYH(ix),h
; the beat
15$:	ld hl,(step)
	ld a,h
	or a,l
	jr nz,16$
	ld (beat),a
16$:	ld a,(beat)
	or a,a
	jr nz,17$
	ld a,#255
	ld (shake),a
	ld a,(part)
	ld e,a
	ld d,#0
	ld hl,#beats
	add hl,de
	ld a,(hl)
17$:	dec a
	ld (beat),a
	ld a,(shake)
	ld b,a
	srl a
	srl a
	srl a
	neg
	add a,b
	ld (shake),a
; six springs
	ld a,(step)
	and a,#3
	add a,a
	ld b,a
	add a,a
	add a,b
	ld (jx),a
	ld a,#6
	ld (left),a
20$:	ld a,(jx)
	add a,a
	ld e,a
	ld d,#0
	ld ix,#spr
	add ix,de
	ld c,0(ix)		; bc: place
	ld b,1(ix)
	ld l,48(ix)		; hl: speed
	ld h,49(ix)
	ld e,l			; speed less a sixteenth of it
	ld d,h
	.rept 4
	sra d
	rr e
	.endm
	or a,a
	sbc hl,de
	ld a,b			; less the place/64
	ld e,c
	rl e
	rla
	rl e
	rla			; a: bits 6 to 13
	ld e,a
	ld a,b
	rlca
	rlca
	sbc a,a
	and a,#0xFF
	bit 7,b
	ld a,#0
	jr z,25$
	ld a,#0xFF
25$:	ld d,a
	or a,a
	sbc hl,de
	push hl			; speed so far
	ld a,(jx)
	or a,a
	jr nz,22$
	ld a,#24
22$:	dec a
	add a,a
	ld e,a
	ld d,#0
	ld hl,#spr
	add hl,de
	ld e,(hl)
	inc hl
	ld d,(hl)
	ld l,c
	ld h,b
	or a,a
	sbc hl,de		; hl: against the one beside it
	ld de,#127
	add hl,de
	ld a,h
	or a,a
	jr nz,24$
	ld a,l
	cp a,#255
	jr z,24$
	cp a,#127		; below 127: it was negative
	pop hl
	ld de,#-24
	jr c,23$
	ld de,#24
23$:	add hl,de
	push hl
24$:	call rnd
	and a,#15
	sub a,#8
	ld e,a
	add a,a
	sbc a,a
	ld d,a
	pop hl
	add hl,de
	ld 48(ix),l
	ld 49(ix),h
	add hl,bc
	ld 0(ix),l
	ld 1(ix),h
	ld hl,#jx
	inc (hl)
	ld hl,#left
	dec (hl)
	jp nz,20$
; the check number: ix still at the last spring
	push ix
	ld a,(turn)
	call spark
	ld hl,(_ck)
	add hl,hl
	jr nc,30$
	inc hl
30$:	ld e,XL(ix)
	ld d,XH(ix)
	add hl,de
	pop iy
	ld e,0(iy)
	ld d,1(iy)
	add hl,de
	ld (_ck),hl
	ld hl,(_ch)
	add hl,hl
	jr nc,31$
	inc hl
31$:	ld a,l
	xor a,YL(ix)
	xor a,48(iy)
	ld e,a
	ld a,(shake)
	xor a,e
	ld l,a
	ld a,h
	xor a,YH(ix)
	xor a,49(iy)
	ld h,a
	ld (_ch),hl
	ld hl,(step)
	inc hl
	ld (step),hl
	pop ix
	ret
; ix: spark number a
spark:	ld ix,#spk
	ld de,#W
	or a,a
	ret z
1$:	add ix,de
	dec a
	jr nz,1$
	ret
; the word at hl less the signed byte a
less:	ld b,b
	push de
	ld e,a
	add a,a
	sbc a,a
	ld d,a
	ld a,(hl)
	sub a,e
	ld (hl),a
	inc hl
	ld a,(hl)
	sbc a,d
	ld (hl),a
	pop de
	ret
; the sparks as figures, at the sprite table 1B00
_sparks::
	push ix
	ld hl,#0x1B00+0x4000
	ld (_va),hl
	call _vset
	ld ix,#spk
	ld b,#NB
1$:	ld a,LIFE(ix)
	or a,a
	jr z,4$
	ld a,XH(ix)		; 160 wide -> 256
	ld c,a
	srl a
	ld e,a
	srl a
	srl a
	add a,e
	add a,c
	jr c,4$
	cp a,#248
	jr nc,4$
	ld d,a
	ld a,YH(ix)		; 224 high -> 192
	ld c,a
	srl a
	srl a
	srl a
	neg
	add a,c
	cp a,#185
	jr nc,4$
	dec a
	out (0xBE),a
	ld a,b
	nop
	nop
	ld a,d
	out (0xBE),a
	nop
	nop
	nop
	xor a,a
	out (0xBE),a
	ld a,b
	rra
	ld a,#15
	jr c,2$
	ld a,#11
2$:	nop
	out (0xBE),a
4$:	ld de,#W
	add ix,de
	djnz 1$
	ld a,#0xD0
	out (0xBE),a
	pop ix
	ret
