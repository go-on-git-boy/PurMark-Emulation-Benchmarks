; Super Vision 8000 Benchmark. Everything in 4 KB: Z80, picture chip S68047, sound chip AY-3-8910
	.module main
	.area CODE (ABS)
	.org 0
SCR	= 0xC000
MCG	= 0x48		; 128 x 96 points, four colours
STEPS	= 315
NS	= 34		; sparks
ND	= 50		; dancers
NSHIP	= 8
	.area RAM (ABS)
	.org 0x8000
vcnt:	.ds 1
due:	.ds 1
play:	.ds 1		; tune, 255 = none
mt:	.ds 1
vola:	.ds 1
volb:	.ds 1
volc:	.ds 1
scene:	.ds 1
step:	.ds 2
secn:	.ds 1
cntd:	.ds 1
pics:	.ds 2
spics:	.ds 1
low:	.ds 1
res:	.ds 16		; pictures (2), lowest (1), spare
chk:	.ds 4
nh:	.ds 1
fh:	.ds 1
; from here on part of the check number
seed:	.ds 2
objs:	.ds 158
curve	= objs+100
want	= objs+101
dist	= objs+102
bars	= objs+110
near	= 0x8100	; page aligned rings
far	= 0x8120
ptf	= 0x8140
ptn	= 0x8160
old	= 0x8180
off	= 0x8200
slope	= 0x8202
wid	= 0x8204
rowr	= 0x8206
cens	= 0x8240
wids	= 0x8280
	.area CODE (ABS)
	di
	im 1
	ld sp,#0x8400
	jp start
hexd:	push af
	rrca
	rrca
	rrca
	rrca
	call hex1
	pop af
hex1:	and #15
	cp #10
	jr c,num1
	sub #9+0x30
num1:	add a,#0x30
	ld (de),a
	inc de
	ret
rnd:	push hl
	push de
	ld hl,(seed)
	ld d,h
	ld e,l
	add hl,hl
	add hl,hl
	add hl,de
	ld de,#0x3619
	add hl,de
	ld (seed),hl
	ld a,h
	pop de
	pop hl
	ret
	.org 0x38
irq:	push af
	push bc
	push de
	push hl
	ld hl,#vcnt
	inc (hl)
	bit 0,(hl)
	jp nz,irqe
	inc hl
	inc (hl)
	inc hl
	ld a,(hl)		; tune
	inc a
	jr z,irqe
	dec a
	ld b,a
	add a,a
	add a,b
	add a,a
	add a,a
	add a,a		; 24 notes each
	ld e,a
	ld d,#0
	ld hl,#tunes
	add hl,de
	ld a,(mt)
	and #3
	jr nz,fade
	ld a,(mt)
	rrca
	rrca
	and #15
	ld e,a
	push hl
	add hl,de
	ld c,#0
	ld a,(hl)
	call note
	ld (vola),a
	pop hl
	ld a,e
	srl a
	add a,#16
	ld e,a
	add hl,de
	ld c,#2
	ld a,(hl)
	call note
	ld (volb),a
	ld a,(mt)
	and #15
	ld b,#24
	jr z,drum
	ld b,#5
drum:	ld a,b
	ld c,#6
	call ay
	ld a,(mt)
	and #7
	ld a,#13
	jr z,drm2
	ld a,#8
drm2:	ld (volc),a
fade:	ld hl,#mt
	inc (hl)
	inc hl
	ld c,#8
	ld b,#3
fad1:	ld a,(hl)
	call ay
	ld a,b
	dec a			; the noise fades three times as fast
	ld a,(hl)
	jr nz,fad2
	sub #2
	jr c,fad3
fad2:	dec a
	cp #15
	jr nc,fad3
	ld (hl),a
	jr fad4
fad3:	ld (hl),#0
fad4:	inc hl
	inc c
	djnz fad1
irqe:	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
; note A (octave * 16 + tone, 255 = none) into register pair C. Gives the loudness
note:	cp #255
	ld b,a
	ld a,#0
	ret z
	push de
	push hl
	ld a,b
	and #15
	add a,a
	ld e,a
	ld d,#0
	ld hl,#notes
	add hl,de
	ld e,(hl)
	inc hl
	ld d,(hl)
	ld a,b
	rrca
	rrca
	rrca
	rrca
	and #15
	ld b,a
	jr nte2
nte1:	srl d
	rr e
nte2:	djnz nte1
	ld a,e
	call ay
	inc c
	ld a,d
	call ay
	pop hl
	pop de
	ld a,#12
	ret
ay:	push af
	ld a,c
	out (0xC1),a
	pop af
	out (0xC0),a
	ret
; mode A of the picture chip
mode:	di
	ld c,#14
	call ay
	ei
	ret
cls:	ld hl,#SCR
	ld de,#SCR+1
	ld bc,#0xBFF
	ld (hl),a
	ldir
	ret
; page of text DE: address, letters, 0 ... 0,0
page:	ld a,#0x02
	call mode
	ld a,#0x20
	push de
	call cls
	pop de
pag1:	ld a,(de)
	ld l,a
	inc de
	ld a,(de)
	ld h,a
	inc de
	or a
	ret z
pag2:	ld a,(de)
	inc de
	or a
	jr z,pag1
	ld (hl),a
	inc hl
	jr pag2
start:	ld hl,#0x8000
	ld de,#0x8001
	ld bc,#0x3F0
	ld (hl),l
	ldir
	ld a,#0x92
	out (0x83),a
	ld a,#0xDC
	ld c,#7
	call ay
	ld de,#title
	call page
	ld b,#120
wt1:	call wait
	djnz wt1
	xor a
run1:	ld (scene),a
	call scen
	ld a,(scene)
	inc a
	cp #4
	jr nz,run1
	jp result
wait:	ld hl,#due
wai1:	ld a,(hl)
	or a
	jr z,wai1
	dec (hl)
	ret
; one of four: jump by the scene through the table behind the call
pick:	ld a,(scene)
	add a,a
	pop hl
	add a,l
	ld l,a
	jr nc,pic1
	inc h
pic1:	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	jp (hl)
scen:	ld a,#255
	ld (play),a
	xor a
	call cls
	ld hl,#objs
	ld b,#158
sce1:	call rnd
	ld (hl),a
	inc hl
	djnz sce1
	ld hl,#old
	ld b,#80
	ld a,#255
sce2:	ld (hl),a
	inc hl
	djnz sce2
	ld hl,#0
	ld (step),hl
	ld (pics),hl
	ld a,#30
	ld (secn),a
	ld a,#9
	ld (cntd),a
	ld hl,#0xFF00
	ld (spics),hl		; pictures of this second 0, lowest 255
	call init
	ld a,(scene)
	add a,a
	add a,a
	add a,a
	ld e,a
	ld d,#0
	ld hl,#names
	add hl,de
	ex de,hl
	ld hl,#SCR+33
nam1:	ld a,(de)
	inc de
	inc a
	jr z,nam2
	dec a
	call glyph
	jr nam1
nam2:	call digit
	ld a,#MCG+2
	call mode
	ld a,(scene)
	di
	ld (play),a
	xor a
	ld (mt),a
	ld (due),a
	ei
loop:	call wait
	call sim
	call sumup
	ld hl,#secn
	dec (hl)
	jr nz,lop1
	ld (hl),#30
	inc hl
	ld a,(hl)
	or a
	jr z,lop0
	dec (hl)
	call digit
lop0:	ld hl,#spics
	ld a,(hl)
	ld (hl),#0
	inc hl
	cp (hl)
	jr nc,lop1
	ld (hl),a
lop1:	ld hl,(step)
	inc hl
	ld (step),hl
	ld de,#STEPS
	or a
	sbc hl,de
	jr z,over
	ld a,(due)
	or a
	jr nz,loop
	call draw
	ld hl,(pics)
	inc hl
	ld (pics),hl
	ld hl,#spics
	inc (hl)
	jr loop
over:	ld a,(scene)
	add a,a
	add a,a
	ld e,a
	ld d,#0
	ld hl,#res
	add hl,de
	ld de,(pics)
	ld (hl),e
	inc hl
	ld (hl),d
	inc hl
	ld a,(low)
	ld (hl),a
	ret
sumup:	ld hl,#seed
	ld b,#160
	xor a
sum1:	rlca
	add a,(hl)
	inc hl
	djnz sum1
	ld hl,#chk
	ld b,#4
sum2:	rlca
	add a,(hl)
	ld (hl),a
	inc hl
	djnz sum2
	ret
init:	call pick
	.dw fini,rini,cini,bini
sim:	call pick
	.dw fsim,rsim,csim,bsim
draw:	call pick
	.dw fdra,rdra,cdra,bdra
; seconds left
digit:	ld a,(cntd)
	ld hl,#SCR+62
; letter A of our own at HL, one byte wide, five lines
glyph:	push de
	push hl
	add a,a
	ld e,a
	ld d,#0
	ld hl,#font
	add hl,de
	ld a,(hl)
	inc hl
	ld l,(hl)
	ld h,a
	pop de
	push de
	ld c,#5
gly1:	xor a
	ld b,#3
gly2:	add hl,hl
	jr nc,gly3
	or #3
gly3:	add a,a
	add a,a
	djnz gly2
	ld (de),a
	ld a,e
	add a,#32
	ld e,a
	jr nc,gly4
	inc d
gly4:	dec c
	jr nz,gly1
	pop hl
	inc hl
	pop de
	ret
; HL = byte of point B,C
addr:	ld a,c
	rrca
	rrca
	rrca
	ld l,a
	and #31
	or #0xC0
	ld h,a
	ld a,l
	and #0xE0
	ld l,a
	ld a,b
	rrca
	rrca
	and #31
	or l
	ld l,a
	ret
; one part of a place: position (HL), speed (HL+2), limit D
axis:	inc hl
	inc hl
	ld a,(hl)
	dec hl
	dec hl
	add a,(hl)
	cp d
	jr nc,axi1
	ld (hl),a
	ret
axi1:	inc hl
	inc hl
	xor a
	sub (hl)
	ld (hl),a
	dec hl
	dec hl
	ret
; B lines of value C downwards from HL
down:	ld a,b
	or a
	ret z
	ld de,#32
dow1:	ld (hl),c
	add hl,de
	djnz dow1
	ret
; town: 16 houses that stand on line C
town:	ld b,#0
tow1:	push bc
	call rnd
	and #31
	add a,#5
	push af
	ld a,c
	dec a
	ld c,a
	call addr
	pop bc			; B = height
	ld de,#-33
tow2:	ld a,#0xAA
	bit 0,b
	jr z,tow3
	ld a,#0x99
tow3:	ld (hl),a
	inc hl
	ld (hl),a
	add hl,de
	djnz tow2
	pop bc
	ld a,b
	add a,#8
	ld b,a
	cp #128
	jr nz,tow1
	ret

; ---- FLIGHT
fini:	ld hl,#ptf
	ld b,#64
fin1:	ld (hl),#96
	inc hl
	djnz fin1
	ld hl,#near
	ld b,#64
fin2:	ld (hl),#22
	inc hl
	djnz fin2
	xor a
	ld (nh),a
	ld (fh),a
	ld ix,#objs
	ld b,#NSHIP
fin3:	call rnd
	and #63
	ld 0(ix),a
	call rnd
	and #31
	ld 1(ix),a
	call fnew
	ld de,#4
	add ix,de
	djnz fin3
	ret
fnew:	call rnd
	and #7
	sub #3
	ld 2(ix),a
	call rnd
	and #3
	dec a
	ld 3(ix),a
	ret
fsim:	ld hl,#objs
	ld b,#NSHIP
fsi1:	ld d,#116
	call axis
	inc hl
	ld d,#58
	call axis
	inc hl
	inc hl
	inc hl
	djnz fsi1
	ld a,(step)
	and #7
	jr nz,fsi2
	call rnd
	and #NSHIP-1
	add a,a
	add a,a
	ld e,a
	ld d,#0
	ld ix,#objs
	add ix,de
	call fnew
fsi2:	ld hl,#nh
	ld b,#6
	ld c,#28
	call walk
	ld a,(step)
	rrca
	ret c
	ld hl,#fh
	ld bc,#0x1636
; new land: head (HL), lowest B, highest C
walk:	ld a,l
	sub #<nh		; ring 0 or 1
	rrca
	rrca
	rrca
	ld e,a
	ld a,(hl)
	or e
	ld e,a
	ld d,#>near
	ld a,(hl)		; the newest is one before the head
	dec a
	xor e
	and #31
	xor e
	push hl
	ld h,d
	ld l,a
	call rnd
	and #7
	sub #3
	add a,(hl)
	cp b
	jr nc,wal1
	ld a,b
wal1:	cp c
	jr c,wal2
	sub #11
wal2:	ld (de),a
	pop hl
	ld a,(hl)
	inc a
	and #31
	ld (hl),a
	ret
fdra:	call ships
	ld c,#0
fdr1:	ld h,#>near
	ld a,(nh)
	add a,c
	and #31
	ld l,a
	ld e,(hl)		; near
	ld a,(fh)
	add a,c
	and #31
	or #32
	ld l,a
	ld a,(hl)		; far
	cp e
	jr nc,fdr2
	ld a,e
fdr2:	ld b,a
	ld a,#96
	sub b
	ld b,a			; B = line of the far top
	ld a,#96
	sub e
	ld e,a			; E = line of the near top
	ld a,c
	or #64
	ld l,a
	ld d,(hl)		; D = old far top
	ld (hl),b
	set 5,l
	ld a,(hl)
	ld (hl),e
	push af			; old near top
	push bc
	ld a,d
	cp b
	jr c,fdr3
	ld a,b
fdr3:	push af			; first line
	push de
	ld b,a
	ld a,c
	add a,a
	add a,a
	ld c,b
	ld b,a
	call addr
	pop de
	pop af
	pop bc			; B far, E near, A first line
	push bc
	push de
	neg
	add a,b
	push bc
	ld b,a
	ld c,#0
	call down
	pop bc
	pop de
	push de
	ld a,e
	sub b
	ld b,a
	ld c,#0x55
	call down
	pop de
	pop bc
	pop af
	ld (hl),#0xFF
	push bc
	ld bc,#32
	add hl,bc
	pop bc
	sub e
	jr nc,fdr4
	xor a
fdr4:	inc a
	push bc
	ld b,a
	ld c,#0xAA
	call down
	pop bc
	inc c
	bit 5,c
	jr z,fdr1
; remember the places, draw
	ld hl,#objs
	ld de,#old
	ld b,#NSHIP
fdr5:	ld a,(hl)
	ld (de),a
	inc hl
	inc de
	ld a,(hl)
	add a,#8
	ld (de),a
	inc de
	inc hl
	inc hl
	inc hl
	djnz fdr5
ships:	ld hl,#old
	ld b,#NSHIP
shi1:	push bc
	ld b,(hl)
	inc hl
	ld c,(hl)
	inc hl
	push hl
	inc c
	jr z,shi2
	dec c
	call xspr
shi2:	pop hl
	pop bc
	djnz shi1
	ret
; ship at B,C, drawn by turning over
xspr:	call addr
	ld ix,#ship
	ld a,b
	and #3
	add a,a
	ld c,a
	ld b,#6
xsp1:	push bc
	ld d,0(ix)
	ld e,1(ix)
	inc ix
	inc ix
	xor a
	ld b,c
	inc b
	jr xsp3
xsp2:	srl d
	rr e
	rra
xsp3:	djnz xsp2
	inc hl
	inc hl
	xor (hl)
	ld (hl),a
	dec hl
	ld a,e
	xor (hl)
	ld (hl),a
	dec hl
	ld a,d
	xor (hl)
	ld (hl),a
	ld bc,#32
	add hl,bc
	pop bc
	djnz xsp1
	ret

; ---- RACE. Things: 5 cars of 4 bytes: line, lane, wait
rini:	ld c,#40
	call town
	ld hl,#objs
	ld bc,#0x0500
rin1:	ld (hl),c
	inc hl
	call rnd
	and #1
	ld (hl),a
	inc hl
	inc hl
	inc hl
	ld a,c
	add a,#11
	ld c,a
	djnz rin1
	ld hl,#0
	ld (curve),hl
	ret
rsim:	ld a,(step)
	and #31
	jr nz,rsi1
	call rnd
	and #15
	sub #8
	ld (want),a
rsi1:	ld hl,#dist
	dec (hl)
	dec (hl)
	dec hl
	ld a,(hl)		; the road bends slowly
	dec hl
	ld b,a
	ld a,(step)
	rrca
	jr c,rsi3
	ld a,b
	cp (hl)
	jr z,rsi3
	sub (hl)
	inc (hl)
	or a
	jp p,rsi3
	dec (hl)
	dec (hl)
rsi3:	ld hl,#objs
	ld b,#5
rsi4:	ld a,(step)
	and #1
	jr nz,rsi5
	ld a,(hl)
	rrca
	rrca
	rrca
	and #7
	inc a
	add a,(hl)
	cp #56
	jr c,rsi6
	inc hl
	call rnd
	and #1
	ld (hl),a
	dec hl
	xor a
rsi6:	ld (hl),a
rsi5:	ld de,#4
	add hl,de
	djnz rsi4
	ret
rdra:	ld hl,#0
	ld (off),hl
	ld (slope),hl
	ld hl,#54*256
	ld (wid),hl
	ld hl,#SCR+95*32
	ld a,#55
rdr1:	ld (rowr),a
	push hl
	ld a,(curve)
	ld e,a
	rlca
	sbc a,a
	ld d,a
	ld hl,(slope)
	add hl,de
	ld (slope),hl
	ld de,(off)
	add hl,de
	ld (off),hl
	ld a,h
	add a,#64
	ld b,a			; B middle
	ld hl,(wid)
	ld de,#-233
	add hl,de
	ld (wid),hl
	ld c,h			; C half the width
	ld a,(rowr)
	ld e,a
	ld d,#0
	ld hl,#cens
	add hl,de
	ld (hl),b
	ld a,l
	add a,#64
	ld l,a
	ld (hl),c
	ld hl,#deep
	add hl,de
	ld a,(dist)
	add a,(hl)
	and #16
	ld d,#0xAA
	jr z,rdr2
	ld d,#0xFF
rdr2:	pop hl
	push hl
	ld a,b
	sub c
	ld e,a			; E left border
	push bc
	rrca
	rrca
	and #31
	ld b,a
	ld c,a
	ld a,#0x55
	inc b
	jr rdr4
rdr3:	ld (hl),a
	inc l
rdr4:	djnz rdr3
	ld a,e
	and #3
	call mask		; A = points right of it
	ld b,a
	ld a,d
	xor #0x55
	and b
	xor #0x55
	ld (hl),a
	inc l
	ld a,c
	pop bc
	push bc
	ld e,a
	ld a,b
	add a,c
	ld c,a			; C right border
	rrca
	rrca
	and #31
	ld b,a
	sub e			; bytes between, plus one
	push bc
	ld b,a
	xor a
	jr rdr6
rdr5:	ld (hl),a
	inc l
rdr6:	djnz rdr5
	pop bc
	ld a,c
	and #3
	call mask
	ld e,a
	ld a,d
	xor #0x55
	and e
	xor d
	ld (hl),a
	ld a,#31
	sub b
	ld b,a
	ld a,#0x55
	inc b
	jr rdr8
rdr7:	inc l
	ld (hl),a
rdr8:	djnz rdr7
	pop bc
	bit 0,d			; line in the middle
	jr z,rdr9
	ld a,b
	rrca
	rrca
	and #31
	ld e,a
	ld a,l
	and #0xE0
	or e
	ld l,a
	ld a,c
	cp #10
	ld (hl),#0x3C
	jr nc,rdr9
	ld (hl),#0x30
rdr9:	pop hl
	ld de,#-32
	add hl,de
	ld a,(rowr)
	cp #44
	jr nz,rdr0
	push hl			; the lines of our own car are finished: draw it now, it flickers less
	call own
	pop hl
	ld a,#44
rdr0:	dec a
	jp p,rdr1
; the other cars
	ld hl,#objs
	ld b,#5
rda1:	push bc
	push hl
	ld c,(hl)		; line
	inc hl
	ld b,(hl)		; lane
	ld a,c
	cp #3
	jr c,rda5
	add a,#<cens
	ld l,a
	ld h,#>cens
	ld d,(hl)		; middle
	add a,#64
	ld l,a
	ld a,(hl)		; half the width
	ld e,a
	srl e
	dec b
	jr z,rda2
	ld a,d
	sub e
	jr rda3
rda2:	ld a,d
rda3:	add a,#2
	ld b,a
	ld a,c
	add a,#40
	ld c,a			; lowest line
	push de
	call addr
	pop de
	ld a,e			; bytes wide: half / 8 + 1, lines: half / 2 + 1
	rrca
	rrca
	rrca
	and #7
	inc a
	ld d,a
	ld c,#0x3C
	srl e
	inc e
rda4:	push hl
	ld b,d
rda6:	ld (hl),c
	inc l
	djnz rda6
	pop hl
	push bc
	ld bc,#-32
	add hl,bc
	pop bc
	ld c,#0xFF
	ld a,e
	cp #4
	jr nz,rda7
	ld c,#0xAA
rda7:	dec e
	jr nz,rda4
rda5:	pop hl
	pop bc
	ld de,#4
	add hl,de
	djnz rda1
	ret
; our own car
own:	ld a,(curve)
	sra a
	add a,#14
	ld e,a
	ld d,#0
	ld hl,#SCR+84*32
	add hl,de
	ld de,#mycar
	ld bc,#0x0A04
; picture DE, B lines of C bytes, nothing shines through except colour 0
puts:	push bc
	push hl
	ld b,c
put1:	ld a,(de)
	inc de
	ld (hl),a
	inc hl
	djnz put1
	pop hl
	ld bc,#32
	add hl,bc
	pop bc
	djnz puts
	ret
; points from A (0 to 3) to the right end of the byte
mask:	push hl
	add a,#<masks
	ld l,a
	ld h,#>masks
	jr nc,mas1
	inc h
mas1:	ld a,(hl)
	pop hl
	ret
masks:	.db 0xFF,0x3F,0x0F,0x03
dots:	.db 0xC0,0x30,0x0C,0x03

; ---- CROWD. Things: 50 dancers (time, speed), 16 lamps
cini:	ret
csim:	ld hl,#objs
	ld b,#ND
csi1:	inc hl
	ld a,(hl)
	and #15
	add a,#8
	dec hl
	add a,(hl)
	ld (hl),a
	inc hl
	inc hl
	djnz csi1
	call rnd
	and #63
	cp #ND
	jr nc,csi2
	add a,a
	ld e,a
	ld d,#0
	ld hl,#objs+1
	add hl,de
	call rnd
	ld (hl),a
csi2:	ld hl,#bars
	ld b,#16
csi3:	ld a,(hl)
	and #15
	jr z,csi4
	dec a
csi4:	ld (hl),a
	inc hl
	djnz csi3
	call csi5
csi5:	call rnd
	and #15
	add a,#<bars
	ld l,a
	ld h,#>bars
	call rnd
	and #15
	ld (hl),a
	ret
cdra:	ld hl,#bars
	ld de,#SCR+8*32
	ld b,#16
cdr1:	push bc
	push hl
	ld a,(hl)
	srl a
	ld c,a
	ex de,hl
	push hl
	ld b,#8
cdr2:	ld a,c
	cp b
	ld a,#0
	jr c,cdr3
	ld a,#0x7F
	bit 2,b
	jr z,cdr3
	ld a,#0xBF
cdr3:	ld (hl),a
	inc hl
	or a
	jr z,cdr4
	or #0xC0
	and #0xFC
cdr4:	ld (hl),a
	ld de,#31
	add hl,de
	djnz cdr2
	pop de
	inc de
	inc de
	pop hl
	inc hl
	pop bc
	djnz cdr1
	ld hl,#objs
	ld c,#17
cdr5:	ld b,#5
cdr6:	push bc
	ld a,(hl)
	inc hl
	inc hl
	push hl
	rlca
	rlca
	and #3
	cp #3
	jr nz,cdr7
	ld a,#1
cdr7:	add a,a		; picture * 28
	add a,a
	ld e,a
	add a,a
	add a,a
	add a,a
	sub e
	ld e,a
	ld d,#0
	ld ix,#dance
	add ix,de
	push bc
	call addr
	pop bc
	ld a,b
	rrca
	rrca
	xor c			; colour of the dancer
	and #3
	ld d,#0xAA
	jr z,cdr8
	dec a
	ld d,#0xFF
	jr z,cdr8
	dec a
	ld d,#0x55
	jr z,cdr8
	ld d,#0xFF
cdr8:	ld b,#14
cdr9:	ld a,0(ix)
	and d
	ld (hl),a
	inc hl
	ld a,1(ix)
	and d
	ld (hl),a
	inc ix
	inc ix
	ld a,l
	add a,#31
	ld l,a
	jr nc,cdra1
	inc h
cdra1:	djnz cdr9
	pop hl
	pop bc
	ld a,b
	add a,#12
	ld b,a
	cp #5+120
	jr c,cdr6
	ld a,c
	add a,#16
	ld c,a
	cp #96
	jr c,cdr5
	ret

; ---- BATTLE. Things: 34 sparks of 4 bytes, then 4 machines of 2 bytes (place, legs)
mach	= objs+NS*4
bini:	ld c,#52
	call town
	ld hl,#mach
	ld b,#4
bin1:	ld (hl),#2
	inc hl
	inc hl
	djnz bin1
	ret
bsim:	ld ix,#objs
	ld b,#NS
bsi1:	ld a,0(ix)
	add a,2(ix)
	ld 0(ix),a
	cp #127
	jr nc,bsi2
	ld a,(step)
	and #3
	jr nz,bsi0
	inc 3(ix)
bsi0:	ld a,1(ix)
	add a,3(ix)
	ld 1(ix),a
	cp #86
	jr c,bsi3
bsi2:	call rnd		; a new spark from one of the machines
	and #3
	ld c,a
	add a,a
	add a,#<mach
	ld l,a
	ld h,#>mach
	ld a,c
	add a,a
	add a,a
	add a,a
	add a,(hl)
	inc a
	add a,a
	add a,a
	ld 0(ix),a
	ld 1(ix),#56
	call rnd
	and #7
	sub #3
	ld 2(ix),a
	call rnd
	and #3
	sub #4
	ld 3(ix),a
bsi3:	ld de,#4
	add ix,de
	djnz bsi1
	ld a,(step)
	ld b,a
	and #3
	ret nz
	ld a,b
	rrca
	and #6
	add a,#<mach
	ld l,a
	ld h,#>mach
	call rnd
	and #2
	dec a
	add a,(hl)
	cp #5
	jr nc,bsi4
	ld (hl),a
bsi4:	inc hl
	inc (hl)
	ret
bdra:	call sparks
	ld hl,#mach
	ld de,#SCR+56*32
	ld b,#4
bdr1:	push bc
	ld c,(hl)		; free bytes on the left
	inc hl
	ld a,(hl)
	inc hl
	push hl
	push de
	ex de,hl
	bit 0,b
	jr z,bdr2
	ld de,#16*32
	add hl,de
bdr2:	push af
	ld de,#robot
	ld b,#12
	call lane
	pop af
	rrca
	ld de,#legs
	jr c,bdr3
	ld de,#legs+32
bdr3:	ld b,#8
	call lane
	pop hl
	ld de,#8
	add hl,de
	ex de,hl
	pop hl
	pop bc
	djnz bdr1
	ld hl,#objs
	ld de,#old
	ld b,#NS
bdr4:	ld a,(hl)
	ld (de),a
	inc hl
	inc de
	ld a,(hl)
	add a,#8
	ld (de),a
	inc de
	inc hl
	inc hl
	inc hl
	djnz bdr4
sparks:	ld de,#old
	ld b,#NS
spa1:	push bc
	ld a,(de)
	ld b,a
	inc de
	ld a,(de)
	ld c,a
	inc de
	inc a
	jr z,spa2
	call addr
	push de
	ld a,b
	and #3
	add a,#<dots
	ld e,a
	ld d,#>dots
	ld a,(de)
	ld c,a
	xor (hl)
	ld (hl),a
	ld de,#32
	add hl,de
	ld a,c
	xor (hl)
	ld (hl),a
	pop de
spa2:	pop bc
	djnz spa1
	ret
; B lines of a machine from DE, C free bytes before it, eight bytes in all
lane:	push bc
	ld b,c
	inc b
	jr lan2
lan1:	ld (hl),#0
	inc hl
lan2:	djnz lan1
	ld b,#4
lan3:	ld a,(de)
	inc de
	ld (hl),a
	inc hl
	djnz lan3
	ld a,#5
	sub c
	ld b,a
	jr lan5
lan4:	ld (hl),#0
	inc hl
lan5:	djnz lan4
	ld a,l
	add a,#24
	ld l,a
	jr nc,lan6
	inc h
lan6:	pop bc
	djnz lane
	ret

; ---- the result
result:	ld a,#255
	ld (play),a
	di
	xor a
	ld bc,#0x0308
rsl0:	call ay
	inc c
	djnz rsl0
	ei
	ld de,#rpage
	call page
	ld hl,#res
	ld de,#SCR+5*32+13
	ld b,#4
rsl1:	push bc
	push hl
	push de
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a			; pictures * 20 / 21 = tenths of a picture a second
	add hl,hl
	add hl,hl
	ld d,h
	ld e,l
	add hl,hl
	add hl,hl
	add hl,de
	ld de,#210
	call divi		; whole pictures C, rest HL
	pop de
	call two
	ld a,#0x2E
	ld (de),a
	inc de
	push de
	ld de,#21
	call divi
	pop de
	ld a,c
	call num1
	ld hl,#7
	add hl,de
	ex de,hl
	pop hl
	inc hl
	inc hl
	ld a,(hl)
	inc hl
	inc hl
	ld c,a
	push de
	call two
	pop de
	push hl
	ld hl,#21
	add hl,de
	ex de,hl
	pop hl
	pop bc
	djnz rsl1
	ld hl,#chk
	ld de,#SCR+10*32+16
	ld b,#4
rsl2:	ld a,(hl)
	inc hl
	call hexd
	djnz rsl2
	ld hl,#chk
	ld de,#expect
	ld b,#4
rsl3:	ld a,(de)
	cp (hl)
	jr nz,rsl5
	inc hl
	inc de
	djnz rsl3
	ld hl,#right
	jr rsl4
rsl5:	ld hl,#wrong
rsl4:	ld de,#SCR+11*32+16
	ld bc,#9
	ldir
stop:	jr stop
divi:	ld c,#0
	or a
div1:	sbc hl,de
	jr c,div2
	inc c
	jr div1
div2:	add hl,de
	ret
; number C with two places
two:	ld a,c
	ld b,#0
two1:	sub #10
	jr c,two2
	inc b
	jr two1
two2:	add a,#10
	push af
	ld a,b
	or a
	call nz,num1
	jr nz,two3
	inc de
two3:	pop af
	jp num1
	.macro T row,col,txt
	.dw SCR+row*32+col
	.ascii txt
	.db 0
	.endm
title:	T 1,2,^|"SUPER VISION 8000 BENCHMARK"|
	T 2,2,^|"VERSION 1"|
	T 5,2,^|"FOUR SCENES, 46 SECONDS."|
	T 6,2,^|"IT PLAYS BY ITSELF AND SHOWS"|
	T 7,2,^|"ITS NUMBERS AT THE END."|
	T 10,2,^|"FLIGHT  LAND AND SHIPS"|
	T 11,2,^|"RACE    ROAD AND CARS"|
	T 12,2,^|"CROWD   FIFTY DANCERS"|
	T 13,2,^|"BATTLE  MACHINES AND SPARKS"|
	.dw 0
rpage:	T 1,2,^|"SUPER VISION 8000 BENCHMARK"|
	T 2,2,^|"VERSION 1"|
	T 4,2,^|"SCENE    REAL FPS   LOWEST"|
	T 5,2,^|"FLIGHT"|
	T 6,2,^|"RACE"|
	T 7,2,^|"CROWD"|
	T 8,2,^|"BATTLE"|
	T 10,2,^|"SAME RUN      "|
	T 11,2,^|"CHECK"|
	T 13,2,^|"FULL SPEED SHOWS"|
	.include "full.s"
	.dw 0
right:	.ascii /RIGHT    /
wrong:	.ascii /DIFFERENT/
	.include "expect.s"
	.include "data.s"
tail:
