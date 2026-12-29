; game.s : PurMark for the TimeTop GameKing (65C02 in an ST2204, 6 MHz; 48 by 32 points in four shades).
; Sixty times a second it puts a picture together itself: it copies the background, sets the figures, draws the lines
; into the one of two pictures that isn't shown, adds every byte of it to the check number and shows it.
; The sound goes to the DAC 7500 times a second from the clock's interrupt, which also counts the pictures' time.
; The numbers TITLE, SLOT, ... come from build.py, which puts them in front of this file.
.setcpu "65C02"
DAC	= $14
PRRL	= $32
DRRL	= $34
DRRH	= $35
LSSAL	= $40
LSSAH	= $41
BUFA	= $20		; high bytes of the two pictures
BUFB	= $22

.segment "ZEROPAGE"
drr:	.res 1		; which 32 KB lie at 8000, as the program wants it
abank:	.res 1		; where the sound is
aptr:	.res 2
playing:.res 1
sub:	.res 1
tick:	.res 2		; sixtieths of a second since the start
back:	.res 1		; the picture being made (high byte)
last:	.res 2		; the tick at which the last one was shown
pn:	.res 2		; number of the picture
tp:	.res 2		; its place in the table
tb:	.res 1
src:	.res 2
dst:	.res 2
rec:	.res 2
w:	.res 1
h:	.res 1
x0:	.res 1
y0:	.res 1
x1:	.res 1
y1:	.res 1
shade:	.res 1
dx_:	.res 1
dy_:	.res 1
sx:	.res 1
sy:	.res 1
major:	.res 1
minor:	.res 1
err:	.res 1
count:	.res 1
side:	.res 1
chk:	.res 4
part:	.res 1		; 0 title, 1 to 4 the scenes
left:	.res 2		; pictures left in this part
t0:	.res 2		; tick at the start of the scene
win:	.res 2		; start of the second being counted
cnt:	.res 1
low:	.res 4
fps:	.res 4
n16:	.res 2
rem:	.res 2
i_:	.res 1

RECORD	= $0300		; the list of the picture, copied here (up to 1 KB)
OPS	= $0700		; the figures of the result page

.segment "CODE"
start:	sei
	cld
	ldx #$ff
	txs
	ldx #$80
:	stz $00,x
	inx
	bne :-
	stz DRRH
	lda #$81
	sta drr
	sta DRRL
	stz LSSAL		; show an empty picture
	lda #BUFA
	sta LSSAH
	ldx #0
:	stz $2000,x
	stz $2100,x
	stz $2200,x
	stz $2300,x
	inx
	bne :-
	lda #BUFB
	sta back
	lda #SILENT_B		; the sound starts on silence
	sta abank
	lda #<SILENT_A
	sta aptr
	lda #>SILENT_A
	sta aptr+1
	lda #125
	sta sub
	lda #<($1000-800)	; 6 MHz / 800 = 7500 times a second
	sta $12
	lda #>($1000-800)
	sta $13
	lda #$44
	sta $16
	lda #$ff
	sta $17
	lda #2
	sta $3E
	stz $3F
	cli

	lda #<TABLE_A
	sta tp
	lda #>TABLE_A
	sta tp+1
	lda #TABLE_B
	sta tb
	stz part
	lda #<TITLE
	sta left
	lda #>TITLE
	sta left+1
	ldx #3
	lda #255
:	sta low,x
	dex
	bpl :-

; ---- the show
frame:	jsr compose
	jsr checksum
	jsr show		; wait for the next sixtieth, then show it
	lda pn
	ora pn+1
	bne :+
	jsr music_from_start	; the first picture: the music begins
:	inc pn
	bne :+
	inc pn+1
:	jsr account
	lda left
	bne :+
	dec left+1
:	dec left
	lda left
	ora left+1
	beq :+
	jmp frame
:	lda part		; the part is over
	cmp #4
	bne :+
	jmp result
:	inc part
	lda #<SLOT
	sta left
	lda #>SLOT
	sta left+1
	jmp frame

; ---- time: how long each scene took, and the fewest pictures in one of its seconds. Called after a picture is shown
account:
	lda part
	beq done_a
	lda left		; its first picture?
	cmp #<SLOT
	bne counting
	lda left+1
	cmp #>SLOT
	bne counting
	jsr music_here		; a scene begins: its own music with it, even if the show is late
	lda last
	sta t0
	sta win
	lda last+1
	sta t0+1
	sta win+1
	stz cnt
done_a:	rts
counting:
	jsr seconds
	lda left+1
	bne done_a
	lda left
	cmp #1
	bne done_a
	; the last picture of the scene: it stays for its sixtieth
	ldx part
	dex
	sec
	lda last
	sbc t0
	sta n16
	lda last+1
	sbc t0+1
	sta n16+1
	inc n16			; from the first picture to the end of the last
	bne :+
	inc n16+1
:	lda n16+1		; fps = 630*60 / ticks, rounded
	lsr
	sta rem+1
	lda n16
	ror
	clc
	adc #<(SLOT*60)
	sta rem
	lda rem+1
	adc #>(SLOT*60)
	sta rem+1
	ldy #0
:	sec
	lda rem
	sbc n16
	sta w
	lda rem+1
	sbc n16+1
	bcc :+
	sta rem+1
	lda w
	sta rem
	iny
	cpy #99
	bne :-
:	tya
	sta fps,x
	rts
; a second is 60 sixtieths after "win"; a picture shown later than that closes it
seconds:
	ldx part
	dex
sagain:	sec
	lda last
	sbc win
	tay
	lda last+1
	sbc win+1
	bne sclose
	cpy #61
	bcc sin
sclose:	lda cnt
	cmp low,x
	bcs :+
	sta low,x
:	stz cnt
	clc
	lda win
	adc #60
	sta win
	bcc sagain
	inc win+1
	bra sagain
sin:	inc cnt
	cpy #60
	bne :+
	lda cnt
	cmp low,x
	bcs :+
	sta low,x
:	rts

music_from_start:
	sei
	lda #MUSIC_B
	sta abank
	stz aptr
	lda #$80
	sta aptr+1
	lda #1
	sta playing
	cli
	rts
; the sound of the scene that begins: AT_B, AT_A from build.py's list
music_here:
	ldx part
	dex
	sei
	lda at_b,x
	sta abank
	lda at_l,x
	sta aptr
	lda at_h,x
	sta aptr+1
	cli
	rts
at_b:	.byte AT0_B,AT1_B,AT2_B,AT3_B
at_l:	.byte <AT0_A,<AT1_A,<AT2_A,<AT3_A
at_h:	.byte >AT0_A,>AT1_A,>AT2_A,>AT3_A

; ---- show the picture that was just made, not more than one in a sixtieth
show:	lda tick
	cmp last
	beq show
	stz LSSAL
	lda back
	sta LSSAH
	eor #BUFA^BUFB
	sta back
:	lda tick
	ldx tick+1
	cmp tick
	bne :-
	sta last
	stx last+1
	rts

; ---- a picture: its list is copied from the cartridge, then done
compose:
	lda tb
	sta drr
	sta DRRL
	ldy #0
	lda (tp),y		; bank
	pha
	iny
	lda (tp),y
	sta src
	iny
	lda (tp),y
	sta src+1
	clc
	lda tp
	adc #3
	sta tp
	bcc :+
	inc tp+1
:	pla
	sta drr
	sta DRRL
	ldy #0			; its length, then the list
	lda (src),y
	sta n16
	iny
	lda (src),y
	sta n16+1
	clc
	lda src
	adc #2
	sta src
	bcc :+
	inc src+1
:	lda #<RECORD
	sta dst
	lda #>RECORD
	sta dst+1
	ldx n16+1
	ldy #0
	cpx #0
	beq crest
cpage:	lda (src),y
	sta (dst),y
	iny
	bne cpage
	inc src+1
	inc dst+1
	dex
	bne cpage
crest:	cpy n16
	beq cdone
	lda (src),y
	sta (dst),y
	iny
	bra crest
cdone:	lda #<RECORD
	sta rec
	lda #>RECORD
	sta rec+1
	; the background: bank, address
	lda (rec)
	sta drr
	sta DRRL
	ldy #1
	lda (rec),y
	sta src
	iny
	lda (rec),y
	sta src+1
	stz dst
	lda back
	sta dst+1
	ldy #0
:	lda (src),y
	sta (dst),y
	iny
	bne :-
	inc src+1
	inc dst+1
:	lda (src),y
	sta (dst),y
	iny
	cpy #128
	bne :-
	lda #3
	jsr skip
; the list: 0 ends it, $FF is a line, anything else a figure that wide
list:	lda (rec)
	bne :+
	rts
:	cmp #$ff
	bne figure
	jsr line
	lda #6
	jsr skip
	bra list
figure:	sta w
	ldy #1
	lda (rec),y
	sta h
	iny
	lda (rec),y
	sta dst
	iny
	lda (rec),y
	clc
	adc back
	sta dst+1
	iny
	lda (rec),y
	sta drr
	sta DRRL
	iny
	lda (rec),y
	sta src
	iny
	lda (rec),y
	sta src+1
frow:	ldy #0
	ldx w
:	lda (dst),y
	and (src)
	inc src
	bne :+
	inc src+1
:	ora (src)
	inc src
	bne :+
	inc src+1
:	sta (dst),y
	iny
	dex
	bne :---
	clc
	lda dst
	adc #12
	sta dst
	bcc :+
	inc dst+1
:	dec h
	bne frow
	lda #7
	jsr skip
	bra list
skip:	clc
	adc rec
	sta rec
	bcc :+
	inc rec+1
:	rts

; a line, one step along the longer side for every point: $FF x0 y0 x1 y1 shade
line:	ldy #1
	lda (rec),y
	sta x0
	iny
	lda (rec),y
	sta y0
	iny
	lda (rec),y
	sta x1
	iny
	lda (rec),y
	sta y1
	iny
	lda (rec),y
	sta shade		; shade*4
	ldx #1
	sec
	lda x1
	sbc x0
	bcs :+
	eor #$ff
	inc a
	ldx #$ff
:	sta dx_
	stx sx
	ldx #1
	sec
	lda y1
	sbc y0
	bcs :+
	eor #$ff
	inc a
	ldx #$ff
:	sta dy_
	stx sy
	lda dx_
	cmp dy_
	bcc :+
	sta major
	lda dy_
	sta minor
	bra :++
:	sta minor
	lda dy_
	sta major
:	lda major
	lsr
	sta err
	lda major
	inc a
	sta count
point:	ldx y0
	lda rows_l,x
	sta dst
	lda rows_h,x
	clc
	adc back
	sta dst+1
	lda x0
	lsr
	lsr
	tay
	lda x0
	and #3
	tax
	ora shade
	phx
	tax
	lda inks,x
	plx
	sta w
	lda keeps,x
	and (dst),y
	ora w
	sta (dst),y
	dec count
	beq ldone
	stz side
	sec
	lda err
	sbc minor
	bpl :+
	clc
	adc major
	inc side
:	sta err
	lda dx_
	cmp dy_
	bcc tall
	clc
	lda x0
	adc sx
	sta x0
	lda side
	beq point
	clc
	lda y0
	adc sy
	sta y0
	bra point
tall:	clc
	lda y0
	adc sy
	sta y0
	lda side
	beq point
	clc
	lda x0
	adc sx
	sta x0
	jmp point
ldone:	rts
keeps:	.byte $3f,$cf,$f3,$fc
inks:	.byte 0,0,0,0, $40,$10,$04,$01, $80,$20,$08,$02, $c0,$30,$0c,$03
rows_l:	.repeat 32,r
	.byte <((31-r)*12)
	.endrepeat
rows_h:	.repeat 32,r
	.byte >((31-r)*12)
	.endrepeat

; ---- the check number: every byte of every picture
checksum:
	stz src
	lda back
	sta src+1
	lda #0
	ldy #0
:	clc
	adc (src),y
	asl
	adc #0
	iny
	bne :-
	inc src+1
:	clc
	adc (src),y
	asl
	adc #0
	iny
	cpy #128
	bne :-
	clc
	adc chk
	sta chk
	clc
	adc chk+1
	sta chk+1
	clc
	adc chk+2
	sta chk+2
	clc
	adc chk+3
	sta chk+3
	rts

; ---- the result page: first "you have been measured" while the teeth close, then the numbers
result:	lda #<HEADLINE
	sta left
:	jsr compose
	jsr show
	dec left
	bne :-
	; the numbers: the background, then one figure for every digit
	jsr compose		; (the table's background, an empty list)
	ldx #0			; where in OPS
	stz i_			; which place
numbers:lda i_
	and #3
	tay
	lda i_
	lsr
	lsr
	phx
	tax			; the scene
	tya
	cmp #2
	bcs :+
	lda fps,x
	bra :++
:	lda low,x
	cmp #255		; no full second was counted
	bne :+
	lda #0
:	plx
	ldy #0			; tens
:	cmp #10
	bcc :+
	sbc #10
	iny
	bra :-
:	sta w			; units
	sty h
	lda i_
	and #1
	bne :+
	lda h
	beq skipd		; no leading nought
	bra :++
:	lda w
:	jsr glyph
skipd:	inc i_
	lda i_
	cmp #16
	bne numbers
	ldy #0			; the check number, eight places from 16 on
:	phy
	tya
	lsr
	tay
	lda chk,y
	ply
	pha
	tya
	and #1
	bne :+
	pla
	lsr
	lsr
	lsr
	lsr
	bra :++
:	pla
	and #15
:	phy
	jsr glyph
	ply
	inc i_
	iny
	cpy #8
	bne :---
	lda chk
	cmp #E0
	bne wrong
	lda chk+1
	cmp #E1
	bne wrong
	lda chk+2
	cmp #E2
	bne wrong
	lda chk+3
	cmp #E3
	bne wrong
	lda #0
	bra :+
wrong:	lda #1
:	jsr glyph		; place 24: OK or NO
	stz OPS,x
	lda #<OPS
	sta rec
	lda #>OPS
	sta rec+1
	jsr list
	jsr show
forever:bra forever
; digit A at place i_: its seven bytes go from the cartridge's list into OPS at X
glyph:	sta n16			; entry = place*16+digit, 7 bytes each
	lda i_
	sta n16+1
	lda #0
	asl n16+1
	rol
	asl n16+1
	rol
	asl n16+1
	rol
	asl n16+1
	rol
	sta rem+1
	lda n16+1
	ora n16
	sta rem
	lda rem			; *7 = *8 - 1
	sta src
	lda rem+1
	sta src+1
	asl src
	rol src+1
	asl src
	rol src+1
	asl src
	rol src+1
	sec
	lda src
	sbc rem
	sta src
	lda src+1
	sbc rem+1
	sta src+1
	clc
	lda src
	adc #<FIGS_A
	sta src
	lda src+1
	adc #>FIGS_A
	sta src+1
	lda #FIGS_B
	sta drr
	sta DRRL
	ldy #0
:	lda (src),y
	sta OPS,x
	inx
	iny
	cpy #7
	bne :-
	rts

; ---- the clock: a byte to the DAC 7500 times a second
irq:	pha
	lda abank
	sta DRRL
	lda (aptr)
	sta DAC
	lda drr
	sta DRRL
	lda playing
	beq itick
	inc aptr
	bne itick
	inc aptr+1
	bne icheck
	lda #$80
	sta aptr+1
	inc abank
icheck:	lda abank
	cmp #END_B
	bne itick
	lda aptr+1
	cmp #END_H
	bne itick
	stz playing		; the music is over
itick:	dec sub
	bne ione
	lda #125
	sta sub
	inc tick
	bne ione
	inc tick+1
ione:	pla
none:	rti

.segment "VECTORS"
	.word none,none,none,none,none,none,none,none,none,none,none,irq,none,none,start,none
