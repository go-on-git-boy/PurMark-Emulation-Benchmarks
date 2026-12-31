; play.s : PurMark on the Casio PV-1000. Squares lie in the whole cartridge; the program sits in the four places that no picture can show (1C00, 3C00, 5C00, 7C00),
; the lists of changes in the 8 bytes of every square that the chip leaves out
	.module play
MAP	= 0xB800
CHR	= 0xBC00
V	= 0xBB00
tick	= V+0		; 59.3 a second
goal	= V+1
mus	= V+2		; bit 0 music, bit 1 the microphone
acc	= V+3
ni	= V+4
nt	= V+5
bank	= V+6
pic	= V+7
scn	= V+8
from	= V+9
left	= V+10
barc	= V+11
barn	= V+12
rowp	= V+13		; 2: the row of the map that is added to the number next
sum	= V+15		; 4
worst	= V+19		; 4
part	= V+24		; 4 x 3
fig	= V+40		; 4 x 16: 0-3 what stood there, 4-5 place, 6 set, 7 shown, 8-9 new place
fx	= V+104
fy	= V+105
col	= V+106
rows	= V+107
which	= V+108
parm	= V+110		; 2
shp	= V+112		; 2
dst	= V+114		; 2
line	= V+116
	.area _HEAD (ABS)
	.org 0
	di
	ld sp,#MAP+0x400
	jp start
	.org 0x38
	jp irq
	.org 0x1C00
irq:	push af
	in a,(0xFC)
	rra
	jr c,pre
	in a,(0xFD)		; one of the signs that come every four lines while the screen is dark. An emulator may paint the picture as late as line 244,
	ld a,(line)		; so the seventh, in line 246, is the time to change it
	inc a
	ld (line),a
	cp #7
	jr c,1$
	xor a
	ld (line),a
	ld a,#1
	out (0xFC),a
	push bc
	push de
	push hl
	ld hl,#tick
	inc (hl)
	call sound
	pop hl
	pop de
	pop bc
1$:	pop af
	ei
	ret
pre:	out (0xFD),a
	ld a,#2
	out (0xFC),a
	pop af
	ei
	ret
; ---- the riff on two voices, root and fifth, and the microphone
sound:	ld hl,#mus
	bit 0,(hl)
	jr z,quiet
	inc hl
	ld a,(hl)
	add a,#13
	ld (hl),a
	inc hl
	inc hl
	jr nc,1$
	ld (hl),#255
	dec hl
	inc (hl)
	inc hl
1$:	inc (hl)
	ld c,(hl)
	ld a,(mus)
	bit 1,a
	jr z,2$
	ld a,c
	cp #9
	jr nc,voice
2$:	ld a,c
	cp #GATE
	jr nc,quiet
	ld a,(ni)
	and #31
	ld e,a
	ld d,#0
	ld hl,#NOTES
	add hl,de
	ld a,(hl)
	out (0xF9),a
	ld e,#32
	add hl,de
	ld a,(hl)
	jr snd3
voice:	ld a,#0x3F
	out (0xF9),a
	bit 1,c
	jr nz,snd3
	ld a,c
	and #1
	add a,a
	add a,a
	add a,a
snd3:	out (0xF8),a
	ret
quiet:	ld a,#0x3F
	out (0xF9),a
	jr snd3
; ---- wait for the tick "goal" + a
later:	ld hl,#goal
	add a,(hl)
	ld (hl),a
wait:	ld a,(tick)
	ld hl,#goal
	sub (hl)
	ret p
	halt
	jr wait
; ---- the four bytes of the number
mix:	ld hl,#sum
	xor (hl)
	rlca
	ld (hl),a
	inc hl
	add a,(hl)
	ld (hl),a
	inc hl
	xor (hl)
	rlca
	ld (hl),a
	inc hl
	add a,(hl)
	ld (hl),a
	ret
; ---- reading a list: 8 bytes of every 32
get:	ld c,(hl)
	inc l
	ld a,l
	and #7
	jr nz,1$
	call hop
1$:	push hl
	ld a,c
	call mix
	pop hl
	ld a,c
	ret
hop:	ld a,l
	add a,#24
	ld l,a
	ret nc
	inc h
	ld a,h
	and #0x1F
	cp #0x1C
	ret nz
	ld a,h
	add a,#4
	ld h,a
	ret
put:	ld (de),a
	inc de
	ld a,e
	and #31
	cp #30
	ret nz
	ld a,e
	add a,#4
	ld e,a
	ret nc
	inc d
	ret
; ---- a whole picture, number a: dark, then the squares of the map. 01-3F so many, 40-7F counting up, 80-FF the same
load:	ld e,a
	add a,a
	add a,e
	ld e,a
	ld d,#0
	ld hl,#PAGES
	add hl,de
	ld a,(hl)
	ld (bank),a
	or #8
	out (0xFF),a
	inc hl
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	ld de,#MAP+2
ld1:	call get
	or a
	ret z
	jp m,ld4
	bit 6,a
	jr nz,ld3
	ld b,a
ld2:	call get
	call put
	djnz ld2
	jr ld1
ld3:	and #63
	ld b,a
	call get
1$:	ld a,c
	call put
	inc c
	djnz 1$
	jr ld1
ld4:	and #127
	ld b,a
	call get
2$:	ld a,c
	call put
	djnz 2$
	jr ld1
show:	ld a,(bank)
	out (0xFF),a
	ret
; ---- a list of changes: how far to go on (255: and more), how many, the squares; none: the end
apply:	ld de,#MAP
ap1:	ld c,(hl)
	inc l
	ld a,l
	and #7
	call z,hop
	ld a,e
	add a,c
	ld e,a
	jr nc,1$
	inc d
1$:	inc c
	jr z,ap1
	ld b,(hl)
	inc l
	ld a,l
	and #7
	call z,hop
	inc b
	dec b
	ret z
ap2:	ld a,(hl)
	ld (de),a
	inc de
	inc l
	ld a,l
	and #7
	call z,hop
	djnz ap2
	jr ap1
; ---- the moving parts: each follows its list of waits and changes
parts:	ld ix,#part
	ld b,#4
p1:	dec 0(ix)
	jr nz,p9
	push bc
	ld l,1(ix)
	ld h,2(ix)
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	ld a,(hl)
	or a
	jr nz,p2
	inc hl			; round again
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	ld a,(hl)
p2:	ld 0(ix),a
	inc hl
	ld 1(ix),l
	ld 2(ix),h
	ex de,hl
	ld a,h
	or a
	jr nz,p3
	or l
	jr z,p8
	ld hl,#mus
	ld a,(hl)
	xor #2
	ld (hl),a
	jr p8
p3:	call apply
p8:	pop bc
p9:	ld de,#3
	add ix,de
	djnz p1
	ret
; ---- the bar: 14 steps
bar:	ld hl,#barc
	ld a,(hl)
	sub #14
	jr nc,1$
	add a,#PICS
	ld (hl),a
	inc hl
	ld a,(hl)
	inc (hl)
	ld c,a
	srl a
	add a,#54
	ld l,a
	ld h,#>MAP
	ld a,c
	cpl
	and #1
	add a,#2
	ld (hl),a
	ret
1$:	ld (hl),a
	ret
; ---- twelve rows of the map go into the number
add12:	ld b,#12
	ld hl,(rowp)
1$:	push bc
	ld b,#7
	xor a
2$:	xor (hl)
	rlca
	inc l
	xor (hl)
	rlca
	inc l
	xor (hl)
	rlca
	inc l
	xor (hl)
	rlca
	inc l
	djnz 2$
	inc hl
	inc hl
	inc hl
	inc hl
	push hl
	call mix
	pop hl
	pop bc
	djnz 1$
	ld a,h
	cp #0xBB
	jr nz,3$
	ld hl,#MAP+2
3$:	ld (rowp),hl
	ret
	.org 0x3C00
start:	ld hl,#V
	ld de,#V+1
	ld bc,#0xF0
	ld (hl),#0
	ldir
	ld hl,#MAP
	ld de,#MAP+1
	ld bc,#0x2FF
	ld (hl),#0
	ldir
	ld a,#0x3F
	out (0xF8),a
	out (0xF9),a
	out (0xFA),a
	ld a,#2
	out (0xFB),a
	ld a,#8
	out (0xFF),a
	ld a,#1
	out (0xFC),a
	ld a,#31
	ld (ni),a
	ld a,#250
	ld (acc),a
	im 1
	ei
	ld a,#1
	ld (mus),a
	call font
	ld hl,#DASH		; the last letter is a dash here
	ld de,#CHR+31*32
	call glyph
	xor a
	call load
	ld a,(tick)
	ld (goal),a
	call show
	ld a,#118
	call later
	ld a,#119
	call later
scenes:	call scene
	ld hl,#scn
	inc (hl)
	ld a,(hl)
	cp #4
	jr nz,scenes
	xor a
	ld (mus),a
	call font
	ld a,#5
	call load
	call result
	call show
1$:	halt
	jr 1$
; ---- the letters: 32 squares in memory, white
font:	ld a,#8
	out (0xFF),a
	ld hl,#FONT
	ld de,#CHR
	ld b,#32
1$:	call glyph
	djnz 1$
	ret
glyph:	ld a,e
	add a,#8
	ld e,a
	ld c,#3
1$:	push hl
	push bc
	ld bc,#8
	ldir
	pop bc
	dec c
	jr z,2$
	pop hl
	jr 1$
2$:	pop af
	ret
; ---- one scene: half a second dark, then PICS pictures, one every four ticks
scene:	ld a,(scn)
	inc a
	call load
	xor a
	ld (pic),a
	ld (barc),a
	ld (barn),a
	ld hl,#fig
	ld b,#64
1$:	ld (hl),a
	inc hl
	djnz 1$
	ld hl,#MAP+2
	ld (rowp),hl
	ld a,(scn)
	add a,a
	add a,a
	add a,a
	ld e,a
	ld d,#0
	ld hl,#LISTS
	add hl,de
	ld ix,#part
	ld b,#4
2$:	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	ld a,(de)
	inc de
	ld 0(ix),a
	ld 1(ix),e
	ld 2(ix),d
	ld de,#3
	add ix,de
	djnz 2$
	ld a,#30
	call later
	call show
	ld a,(tick)
	ld (from),a
	ld a,#30
	ld (left),a
pl:	call parts
	call bar
	ld a,#1
	call later
	xor a
	call prep
	ld a,#1
	call prep
	ld a,#1
	call later
	xor a
	call flip
	ld a,#1
	call flip
	ld a,#2
	call prep
	ld a,#3
	call prep
	ld a,#1
	call later
	ld a,#2
	call flip
	ld a,#3
	call flip
	call add12
	ld a,#1
	call later
	ld hl,#left
	dec (hl)
	jr nz,3$
	ld (hl),#30
	dec hl			; how long did these 30 take?
	ld a,(tick)
	ld b,(hl)
	ld (hl),a
	sub b
	ld c,a
	ld hl,#worst
	ld a,(scn)
	add a,l
	ld l,a
	ld a,(hl)
	cp c
	jr nc,3$
	ld (hl),c
3$:	ld hl,#pic
	inc (hl)
	ld a,(hl)
	cp #PICS
	jr nz,pl
	ret
; ---- the numbers of the result page
result:	ld hl,#MAP+6*32+2+23
	ld de,#worst
	ld b,#4
1$:	push hl
	ld a,(de)
	inc de
	push de
	ld e,a
	ld d,#0
	ld hl,#1779		; 30 pictures at 59.3 ticks a second
	ld c,#0
	or a
2$:	sbc hl,de
	jr c,3$
	inc c
	jr nz,2$
3$:	pop de
	pop hl
	ld a,c
	ld c,#0
4$:	sub #10
	jr c,5$
	inc c
	jr 4$
5$:	add a,#0xE0+22+10
	inc hl
	ld (hl),a
	dec hl
	ld a,c
	add a,#0xE0+22
	ld (hl),a
	push bc
	ld bc,#64
	add hl,bc
	pop bc
	djnz 1$
	ld hl,#MAP+16*32+2+17
	ld de,#sum
	ld b,#4
6$:	ld a,(de)
	rrca
	rrca
	rrca
	rrca
	call hex
	ld a,(de)
	call hex
	inc de
	djnz 6$
	ld hl,#sum
	ld de,#EXPECT
	ld b,#4
7$:	ld a,(de)
	cp (hl)
	jr nz,8$
	inc hl
	inc de
	djnz 7$
	ret
8$:	ld hl,#MAP+18*32+2+4
	ld (hl),#0xE0+12
	inc hl
	ld (hl),#0xE0+13
	inc hl
	ld (hl),#0xE0+17
	ret
hex:	and #15
	cp #10
	jr c,1$
	sub #10+22
1$:	add a,#0xE0+22
	ld (hl),a
	inc hl
	ret
	.org 0x5C00
; ---- the figures: four, each with its own two sets of four squares in memory. prep draws figure a into the set that doesn't show, flip shows it
place:	ld e,a
	add a,a
	add a,a
	add a,a
	add a,a
	ld ix,#fig
	ld c,a
	ld b,#0
	add ix,bc
	ret
prep:	call place
	ld a,e
	add a,#>CHR
	ld h,a			; the set: 128 bytes
	ld a,6(ix)
	rrca
	ld l,a
	ld (dst),hl
	ld a,(scn)
	rrca
	rrca
	rrca
	srl c
	add a,c
	ld c,a
	ld iy,#PARM
	add iy,bc
	ld a,7(iy)
	ld (col),a
	ld a,(pic)
	ld b,a
	ld c,2(iy)
	xor a
1$:	add a,b
	dec c
	jr nz,1$
	add a,3(iy)
	ld c,a
	ld h,#>SINE
	and #63
	ld l,a
	ld a,(hl)
	add a,0(iy)
	ld d,a			; across
	ld a,c
	add a,#16
	and #32
	rrca
	add a,6(iy)
	ld l,a
	ld h,#>SHAPES
	ld (shp),hl
	ld c,4(iy)
	xor a
2$:	add a,b
	dec c
	jr nz,2$
	add a,5(iy)
	and #63
	ld l,a
	ld h,#>SINE
	ld a,(hl)
	srl a
	srl a
	add a,1(iy)
	ld e,a			; down
	and #7
	ld (fy),a
	ld a,d
	and #7
	ld (fx),a
	ld a,e
	and #0xF8
	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	ld a,d
	rrca
	rrca
	rrca
	and #31
	add a,#2
	ld c,a
	ld b,#>MAP
	add hl,bc
	ld 8(ix),l
	ld 9(ix),h
	ld de,(dst)
	set 3,e
	call one
	inc hl
	call one
	ld bc,#31
	add hl,bc
	call one
	inc hl
	call one
; the eight rows of the figure: a dark edge and one colour
	ld b,#8
	ld a,(fy)
	ld c,a
3$:	push bc
	ld hl,(shp)
	ld d,(hl)
	ld a,l
	add a,#8
	ld l,a
	ld b,(hl)
	sub #7
	ld l,a
	ld (shp),hl
	ld h,b
	ld e,#0
	ld l,e
	ld a,(fx)
	or a
	jr z,5$
4$:	srl d
	rr e
	srl h
	rr l
	dec a
	jr nz,4$
5$:	push hl
	push de
	ld a,c
	cp #8
	jr nc,6$
	sub #64-8
6$:	add a,#64
	ld hl,(dst)
	add a,l
	ld l,a
	pop de
	pop bc
	push de
	push bc
	ld a,d
	call half
	pop bc
	pop de
	ld b,c
	ld a,e
	call half
	pop bc
	inc c
	djnz 3$
	ret
; mask a, points b, place hl, colour (col); hl 32 further
half:	cpl
	ld d,a
	inc a
	jr nz,1$
	ld a,l
	add a,#32
	ld l,a
	ret
1$:	ld a,(col)
	ld e,a
	ld a,(hl)
	and d
	bit 0,e
	jr z,2$
	or b
2$:	ld (hl),a
	ld a,l
	add a,#8
	ld l,a
	ld a,(hl)
	and d
	bit 1,e
	jr z,3$
	or b
3$:	ld (hl),a
	ld a,l
	add a,#8
	ld l,a
	ld a,(hl)
	and d
	bit 2,e
	jr z,4$
	or b
4$:	ld (hl),a
	ld a,l
	add a,#16
	ld l,a
	ret
; the square that stands at hl, copied to de; under the figure itself: what it hides
one:	push hl
	ld a,(hl)
	cp #0xE0
	jr c,1$
	and #3
	push ix
	pop hl
	add a,l
	ld l,a
	ld a,(hl)
1$:	ld l,a
	ld h,#0
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld a,(bank)
	or h
	ld h,a
	set 3,l
	ld bc,#24
	ldir
	ld a,e
	add a,#8
	ld e,a
	pop hl
	ret
flip:	call place
	ld de,#31
	ld a,7(ix)
	or a
	jr z,1$
	ld l,4(ix)
	ld h,5(ix)
	ld a,0(ix)
	ld (hl),a
	inc hl
	ld a,1(ix)
	ld (hl),a
	add hl,de
	ld a,2(ix)
	ld (hl),a
	inc hl
	ld a,3(ix)
	ld (hl),a
1$:	ld l,8(ix)
	ld h,9(ix)
	ld 4(ix),l
	ld 5(ix),h
	ld a,6(ix)
	add a,a
	add a,a
	srl c
	add a,c
	add a,#0xE0
	ld b,a
	ld a,(hl)
	ld 0(ix),a
	ld (hl),b
	inc b
	inc hl
	ld a,(hl)
	ld 1(ix),a
	ld (hl),b
	inc b
	add hl,de
	ld a,(hl)
	ld 2(ix),a
	ld (hl),b
	inc b
	inc hl
	ld a,(hl)
	ld 3(ix),a
	ld (hl),b
	ld a,6(ix)
	xor #1
	ld 6(ix),a
	ld 7(ix),#1
	ret
	.include "tables.inc"
