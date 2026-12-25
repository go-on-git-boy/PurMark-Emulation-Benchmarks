; fixed.s : the 2 KB that are always there, F800 to FFFF: start, order of the parts, sound in the dark lines, placing, letters
	.include "com.inc"
	.org $F800
boot:	sei
	cld
	ldx #$FF
	txs
	inx
	txa
@1:	sta 0,x
	inx
	bne @1
	lda #8
	sta AUDV0
	lda #START	; part 0 comes first
	sta phase
	jsr first
	jsr take
	lda #1
	sta new
	jmp dark0
; ---- a picture ends here: 70 dark lines, 35 ticks of the sound
kend:	sta WSYNC
	lda #2
	sta VBLANK
	lda #0
	sta COLUBK
	jsr take
	W
dark0:	ldy #0
	sty tk
	jsr tick2	; the first sample, on this very line
	lda #0
	sta GRP0
	sta GRP1
	W
	lda #0
	sta ENAM0
	sta ENAM1
	sta ENABL
	sta PF0
	sta PF1
	sta PF2
	sta VDELP0
	sta VDELP1
	sta REFP0
	sta REFP1
	sta HMCLR
	T
	W
	lda new
	beq @1
	lda #0
	sta new
	jsr $F000	; the part begins: the bank with its sums
	jmp @2
@1:	jsr $F003
@2:	T
	W
	lda tk
	cmp #13
	bcc @2
	lda #2
	sta VSYNC
	T
	W
	T
	lda #0
	sta VSYNC
	W
	jsr next
	ldx new		; a part begins: one black picture, time to prepare
	beq @5
	lda #<blk
	sta kv
	lda #>blk
	sta kv+1
	jsr $F009
	jmp @3
@5:	jsr $F006
@3:	T
	W
	lda tk
	cmp #34
	bcc @3
	sta WSYNC	; the last sample of the dark
	ldy #34
	lda sb
	sta BANK
	lda (tp),y
	bit nib
	bvc @4
	lsr
	lsr
	lsr
	lsr
@4:	sta AUDV0
	lda #0
	sta VBLANK
	ldy #95
	bit nib
	ldx phase
	lda hbt,x
	bpl hud		; the four scenes have the bar
	jmp (kv)	; the drawing code: its first line is the next one, its sound comes in every second line
hbt:	.byte $80,$00,$00,$00,$00,$80,$80	; colour around the bar
; the bar at the top right: 3 double lines, rows 95 to 93, y counts on
hud:	sta t3
	lda #1
	sta CTRLPF
	lda #$1E
	sta COLUPF
hudl:	HM
	lda t3
	sta COLUBK
	lda #0
	sta PF0
	sta PF1
	SL 16
	jsr hudr
	HM
	lda t3
	sta COLUBK
	lda #0
	sta PF0
	sta PF1
	SND
	SL 3
	lda bar
	sta PF1
	lda bar+1
	sta PF0
	lda #0
	sta COLUBK
	dey
	cpy #92
	bne hudl
	jmp (kv)	; goes on with y=92
hudr:	lda bar
	sta PF1		; 44
	lda bar+1
	sta PF0		; 50
	lda #0
	sta COLUBK
	rts
; what next worked out becomes true
take:	lda nsp		; 40 cycles with jsr
	sta sp
	lda nsp+1
	sta sp+1
	lda ntp
	sta tp
	lda ntp+1
	sta tp+1
	lda nsb
	sta sb
	lda nnib
	sta nib
	rts
; the sound of a dark double line. x stays
tick:	sta WSYNC
	ldy tk
tick2:	lda sb
	sta BANK
	lda (tp),y
	bit nib
	bvc @1
	lsr
	lsr
	lsr
	lsr
@1:	sta AUDV0
	lda lb
	sta BANK
	inc tk
	rts
; where the next picture's sound is, and whether a new part begins
next:	T
	inc step
	bne @1
	inc step+1
@1:	ldx phase
	lda step
	cmp lenl,x
	bne same
	W
	lda step+1
	cmp lenh,x
	bne same2
	cpx #6
	beq @2
	inc phase
@2:	T
first:	ldx phase
	lda #0
	sta step
	sta step+1
	W
	lda lbank,x
	sta lb
	inc new
	jmp calc
same:	W
same2:	T
	W
calc:	T
	lda step
	ldy step+1
	sty t1
	W
	ldx phase
	cpx #1		; FLIGHT has new shapes all the time: only 8 pictures in a bank, 16 in the others
	bne @1
	and #3
	sta t0
	lda step
	and #4
	asl
	ora t0
	sta t0
	lda step
	asl
	rol t1
	jmp @2
@1:	and #15
	sta t0
	lda step
@2:	sta t2
	T
	lda t2
	lsr t1		; the number of the bank: step/16 or step/8
	ror
	W
	lsr t1
	ror
	lsr t1
	ror
	lsr
	clc
	adc base,x
	sta nsb
	lda t0
	and #8
	asl
	asl
	asl
	sta nnib
	lda t0
	and #7
	sta t0
	T
	lda enl,x
	sta kv
	W
	lda enh,x
	sta kv+1
	lda tph,x
	sta ntp+1
	ldy t0
	lda gl,y
	sta nsp
	lda gh,y
	sta nsp+1
	lda gt,y
	sta ntp
	T
	W
	rts
; the drawing code of each part
enl:	.byte <t_top,$00,<rc_top,$18,<bt_top,$18,$18
enh:	.byte >t_top,$F5,>rc_top,$F5,>bt_top,$F5,$F5
tph:	.byte $F4,$F2,$F4,$F4,$F4,$F4,$F4
gl:	.byte 0,96,0,96,0,96,0,96
gh:	.byte $F0,$F0,$F1,$F1,$F2,$F2,$F3,$F3
gt:	.byte 0,35,70,105,140,175,210,245-0
lenl:	.byte <240,<630,<630,<630,<630,<240,<16
lenh:	.byte >240,>630,>630,>630,>630,>240,>16
base:	.byte 0,15,94,134,174,214,229
lbank:	.byte 240,241,242,243,244,245,245
; places object x at a (0 to 149). Used up: the line, y
	.if (* & 255)>230
	.res 256-(* & 255),0
	.endif
pos:	sta WSYNC
	sec
@1:	sbc #15
	bcs @1
	tay
	sta RESP0,x
	lda fine-241,y
	sta HMP0,x
	rts
fine:	.byte $70,$60,$50,$40,$30,$20,$10,$00,$F0,$E0,$D0,$C0,$B0,$A0,$90
; in the dark: object x to a-OFS, 0 to 135, two double lines, first line to first line. Moved by the next HMOVE
posd:	stx t3
	sta WSYNC
	sec
@1:	sbc #15
	bcs @1
	sta RESP0,x
	tax
	T
	W
	lda fine-241,x
	ldx t3
	sta HMP0,x
	T
	rts
; empties the memory of a part. Starts and ends in the second line of a tick
clr:	ldx #own
@1:	T
	W
	lda #0
	.repeat 8
	sta 0,x
	inx
	.endrepeat
	cpx #own+32
	bcc @1
	rts
blk:	sta WSYNC
	lda #0
	sta COLUBK
	sta PF0
	sta PF1
	sta WSYNC
	jsr snd
	dey
	bpl blk
	jmp kend
snd:	SND		; the sound of a double line for places with time: 31 cycles
	rts
rnd:	lda rs		; a shift register of 16 bits, one step. 26 cycles with jsr
	asl
	rol rs+1
	bcc @1
	eor #$2D
@1:	sta rs
	rts
; a goes into the check number: 53 cycles with jsr
sum:	eor ch
	asl
	rol ch+1
	adc #0
	sta ch
	clc
	adc ck
	sta ck
	lda ck+1
	rol
	eor ch+1
	sta ck+1
	rts
; the bar at the top right for this step: a square every 50 pictures. One tick, second line to second line
barset:	lda step
	lsr		; 1 is the first one here
	ora step+1
	bne @1
	sta bar
	sta bar+1
	lda #50
	sta barc
@1:	T
	W
	dec barc
	bne @2
	lda #50
	sta barc
	sec
	rol bar
	rol bar+1
@2:	rts
	.include "race_top.s"
	.include "battle_t.s"
	.include "title_t.s"
	.include "fixed.inc"
	.res $FFF0-*,0
	.byte $85,$3E,$A9,0	; tells Stella the kind of cartridge
	.res $FFFA-*,0
	.word boot,boot,boot
