; engine.s : start, interrupts, the player of a scene and the building of MARIA's object lists. Fixed bank, C000 to FFFF
	.globl start,ticks,zone,ready,bank,col,vecram,slo,shi,sxx,syy,done,late,vb,start_scene,next_step,draw,wait,blank,stp,stb,mus,musicon,hdrb,hdrh,msl,ldp,nslots,clean,fartoff
BACKG=0x20
WSYNC=0x24
CTRL=0x3C
	.globl xl,xh,yl,yh,vxl,vxh,vyl,vyh,life,fall_,bounce_,sparks_move
NB=10
	.section .zp.bss,"aw",@nobits
fall_:	.zero 1
bounce_:	.zero 1
ticks:	.zero 2
zone:	.zero 1
ready:	.zero 1		; high part of the list of strips that shall be shown next, 0: nothing new
bank:	.zero 1
stp:	.zero 2		; where the plan of the scene is read
stb:	.zero 1
mus:	.zero 2
mfr:	.zero 1
msl:	.zero 2
musicon: .zero 1
vb:	.zero 1		; which of the two sets of lists is being built: 0x50 or 0x58
hdrb:	.zero 1
hdrh:	.zero 1
ldp:	.zero 2
nslots:	.zero 1
p:	.zero 2
q:	.zero 2
w:	.zero 2
mw:	.zero 2
e0:	.zero 1
e1:	.zero 1
e2:	.zero 1
e3:	.zero 1
bx:	.zero 1
by:	.zero 1
n:	.zero 1
fl:	.zero 1
sx_:	.zero 1
yy:	.zero 1
zpos:	.zero 14
	.section .bss,"aw",@nobits
xl:	.zero NB
xh:	.zero NB
yl:	.zero NB
yh:	.zero NB
vxl:	.zero NB
vxh:	.zero NB
vyl:	.zero NB
vyh:	.zero NB
life:	.zero NB
col:	.zero 196	; 14 colours for each of 14 strips, colour by colour
vecram:	.zero 32
colnew:	.zero 196
newcol:	.zero 1	; pages for each strip, for both sets
vshow:	.zero 1
slo:	.zero 80
shi:	.zero 80
sxx:	.zero 80
syy:	.zero 80
	.section .text,"ax",@progbits
start:	sei
	cld
	lda #7
	sta 0x01
	lda #0x60
	sta CTRL
	lda #0
	sta 0x38
	sta 0x20
	ldx #0xFF
	txs
	lda #3			; the cartridge: its own memory and pages of pictures
	sta 0x8003
	ldx #0x40
	lda #0
1:	sta 0,x
	inx
	bne 1b
2:	sta 0x1800,x
	sta 0x1900,x
	sta 0x1A00,x
	sta 0x1B00,x
	sta 0x1C00,x
	sta 0x1D00,x
	sta 0x1E00,x
	sta 0x1F00,x
	sta 0x2200,x
	sta 0x2300,x
	sta 0x2400,x
	sta 0x2500,x
	sta 0x2600,x
	sta 0x2700,x
	inx
	bne 2b
	lda #0x00
	sta __rc0
	lda #0x28
	sta __rc0+1
	jsr lists
	lda #0x57
	sta 0x2C
	lda #0x40
	sta 0x30
3:	bit 0x28
	bmi 3b
4:	bit 0x28
	bpl 4b
	lda #0x40
	sta CTRL
	jmp main
; the two lists of strips at 5E00 and 5E80: 10 empty lines, 14 strips with an interrupt each, and one interrupt below
lists:	ldx #0
1:	lda dll,x
	sta 0x5700,x
	sta 0x5780,x
	sta 0x5740,x
	inx
	cpx #dllend-dll
	bne 1b
	ldx #14*3-3		; the second set has its own object lists
2:	lda 0x5780+4,x
	clc
	adc #8
	sta 0x5780+4,x
	dex
	dex
	dex
	bpl 2b
	ldx #14*3-3
3:	lda #0x5F
	sta 0x5740+4,x
	lda #0xF0
	sta 0x5740+5,x
	dex
	dex
	dex
	bpl 3b
	jmp clean2
dll:	.byte 0x08,0x5F,0xF0
	.byte 0xCF,0x50,0x00,0xCF,0x50,0x80,0xCF,0x51,0x00,0xCF,0x51,0x80,0xCF,0x52,0x00,0xCF,0x52,0x80,0xCF,0x53,0x00
	.byte 0xCF,0x53,0x80,0xCF,0x54,0x00,0xCF,0x54,0x80,0xCF,0x55,0x00,0xCF,0x55,0x80,0xCF,0x56,0x00,0xCF,0x56,0x80
	.byte 0x80,0x5F,0xF0,0x0F,0x5F,0xF0,0x0F,0x5F,0xF0
dllend:
; every strip empty and black
clean:	lda #0x40
	sta 0x30
	jsr wait
clean2:	ldx #0
	txa
1:	sta 0x5000,x
	sta 0x5100,x
	sta 0x5200,x
	sta 0x5300,x
	sta 0x5400,x
	sta 0x5500,x
	sta 0x5600,x
	sta 0x5800,x
	sta 0x5900,x
	sta 0x5A00,x
	sta 0x5B00,x
	sta 0x5C00,x
	sta 0x5D00,x
	sta 0x5E00,x
	inx
	bne 1b
	ldx #127
2:
	sta 0x5F80,x
	sta 0x5F80,x
	dex
	bpl 2b
	ldx #80
9:	sta shi-1,x
	dex
	bne 9b
	ldx #182
3:	sta col-1,x
	dex
	bne 3b
	ldx #14
	lda #0x40		; the last one is the picture mode
6:	sta col+13*14-1,x
	dex
	bne 6b
	rts
nmi:	pha
	txa
	pha
	tya
	pha
	cld
	ldy zone
	cpy #14
	beq last
	tya
	ora vshow
	tax
	lda vecram,x
	sta 0x8001
	sta WSYNC
	lda col,y
	bit 0x40
	sta 0x20
	lda col+14,y
	sta 0x21
	lda col+28,y
	sta 0x22
	lda col+42,y
	sta 0x23
	lda col+56,y
	sta 0x25
	lda col+70,y
	sta 0x26
	lda col+84,y
	sta 0x27
	lda col+98,y
	sta 0x29
	lda col+112,y
	sta 0x2A
	lda col+126,y
	sta 0x2B
	lda col+140,y
	sta 0x2D
	lda col+154,y
	sta 0x2E
	lda col+168,y
	sta 0x2F
	lda col+182,y
	sta CTRL
	inc zone
out:	pla
	tay
	pla
	tax
	pla
irq:	rti
last:	sta WSYNC
	lda #0
	sta zone
	bit 0x40
	bit 0x40
	sta 0x20
	inc ticks
	bne 1f
	inc ticks+1
1:	lda ready
	beq 2f
	and #8			; 58: the second set
	beq 3f
	lda #0x80
	sta 0x30
	lda #16
	sta vshow
	bne 4f
3:	lda #0
	sta 0x30
	sta vshow
4:	lda #0
	sta ready
	lda newcol
	beq 2f
	ldx #196
7:	lda colnew-1,x
	sta col-1,x
	dex
	bne 7b
	stx newcol
2:	lda musicon
	beq out
	lda #MUSICBANK
	sta 0x8000
	dec mfr
	bne 5f
	lda #5
	sta mfr
	ldy #0
	lda msl
	sta mw
	clc
	lda msl+1
	sta mw+1
	lda (mw),y
	sta 0x450
	lda mw+1
	adc #>MUSLOT
	sta mw+1
	lda (mw),y
	sta 0x452
	lda mw+1
	adc #>MUSLOT
	sta mw+1
	lda (mw),y
	sta 0x454
	lda mw+1
	adc #>MUSLOT
	sta mw+1
	lda (mw),y
	sta 0x456
	inc msl
	bne 5f
	inc msl+1
5:	ldy #0
	lda mus
	sta mw
	lda mus+1
	sta mw+1
	lda (mw),y
	tax
	lsr
	lsr
	lsr
	lsr
	ora #0xA0
	sta 0x453
	txa
	and #15
	ora #0xA0
	sta 0x455
	clc
	lda mw+1
	adc #>MUSFR
	sta mw+1
	lda (mw),y
	tax
	lsr
	lsr
	lsr
	lsr
	ora #0xA0
	sta 0x457
	txa
	and #15
	sta 0x19
	lda mw+1
	adc #>MUSFR
	sta mw+1
	lda (mw),y
	tax
	and #31
	sta 0x18
	txa
	lsr
	lsr
	lsr
	lsr
	lsr
	sta 0x1A
	inc mus
	bne 6f
	inc mus+1
	lda mus+1
	cmp #>MUSEND
	bne 6f
	lda #0
	sta musicon
	sta 0x451
	sta 0x453
	sta 0x455
	sta 0x457
	sta 0x19
	sta 0x1A
6:	lda bank
	sta 0x8000
	jmp out
wait:	lda ticks
1:	cmp ticks
	beq 1b
	rts
blank:	jmp clean
	.macro BANK
	sta bank
	sta 0x8000
	.endm
; n columns: a list of 4 bytes each at (stp): strip of the cartridge, column there, column in the memory, how many and which half
loads:	ldy #0
	lda (stp),y
	sta n
	inc stp
	bne 1f
	inc stp+1
1:	ldy #0
	lda (stp),y
	sta e0
	iny
	lda (stp),y
	sta e1
	iny
	lda (stp),y
	sta e2
	iny
	lda (stp),y
	sta e3
	clc
	lda stp
	adc #4
	sta stp
	bcc 2f
	inc stp+1
2:	lda e0
	and #3
	asl
	asl e3
	bcc 3f
	ora #8
3:	lsr e3
	tax
	lda cprt,x
	sta q
	lda cprt+1,x
	sta q+1
	lda e0
	lsr
	lsr
	BANK
	ldx e1
	ldy e2
	jmp (q)
back:	lda stb
	BANK
	dec n
	bne 1b
	rts
	.macro COPY name,s,d
\name:
	.irp k,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15
	lda \s+\k*256,x
	sta \d+\k*256,y
	.endr
	inx
	iny
	dec e3
	beq 1f
	jmp \name
1:	jmp back
	.endm
	COPY cp0,0x8000,0x4000
	COPY cp1,0x9000,0x4000
	COPY cp2,0xA000,0x4000
	COPY cp3,0xB000,0x4000
	COPY cp4,0x8000,0x6000
	COPY cp5,0x9000,0x6000
	COPY cp6,0xA000,0x6000
	COPY cp7,0xB000,0x6000
cprt:	.short cp0,cp1,cp2,cp3,cp4,cp5,cp6,cp7
; pieces of lists: how many, then where to, how long, what
heap:	ldy #0
	lda (stp),y
	sta n
	jsr one
1:	ldy #0
	lda (stp),y
	sta q
	iny
	lda (stp),y
	sta q+1
	iny
	lda (stp),y
	sta e0
	clc
	lda stp
	adc #3
	sta stp
	bcc 2f
	inc stp+1
2:	ldy #0
3:	lda (stp),y
	sta (q),y
	iny
	cpy e0
	bne 3b
	clc
	tya
	adc stp
	sta stp
	bcc 4f
	inc stp+1
4:	dec n
	bne 1b
	rts
one:	inc stp
	bne 1f
	inc stp+1
1:	rts
; colours of figures, 12 bytes; how the strips begin, 14 times 41 bytes; first loads; first lists. hdrb, hdrh: where
start_scene:
	lda hdrb
	sta stb
	BANK
	lda hdrh
	sta stp+1
	lda #0
	sta stp
	ldy #0
1:	lda (stp),y
	sta colnew,y
	iny
	cpy #196
	bne 1b
	lda #1
	sta newcol
	ldx #0
2:	lda (stp),y
	sta 0x31,x
	iny
	inx
	cpx #3
	bne 3f
	inx
3:	cpx #7
	bne 4f
	inx
4:	cpx #11
	bne 5f
	inx
5:	cpx #15
	bne 2b
	clc
	lda #208
	sta stp
	ldx #0
6:	lda zlo,x
	sta p
	sta q
	lda zhi,x
	ora #0x50
	sta p+1
	ora #8
	sta q+1
	ldy #40
7:	lda (stp),y
	sta (p),y
	sta (q),y
	dey
	bpl 7b
	clc
	lda stp
	adc #41
	sta stp
	bcc 8f
	inc stp+1
8:	lda zlo,x		; figures come behind the 41 bytes of the background
	ora #41
	sta zbeg,x
	inx
	cpx #14
	bne 6b
	ldy #0
	lda (stp),y
	beq 9f
	jsr loads
	jmp 10f
9:	jsr one
10:	ldy #0
	lda (stp),y
	beq 11f
	jmp heap
11:	jmp one
; the plan of one step
next_step:
	lda stb
	BANK
	ldy #0
	lda (stp),y
	bpl 1f
	iny			; goes on in another piece of the cartridge
	lda (stp),y
	pha
	iny
	lda (stp),y
	sta stp+1
	lda #0
	sta stp
	pla
	sta stb
	jmp next_step
1:	sta fl
	jsr one
	lsr fl
	bcc 3f
	ldy #0
	lda (stp),y
	sta p
	iny
	lda (stp),y
	sta p+1
	jsr one
	jsr one
	lda hdrb
	BANK
	ldy #13
	lda vb
	and #8
	bne 12f
2:	lda (p),y
	sta vecram,y
	dey
	bpl 2b
	bmi 13f
12:	lda (p),y
	sta vecram+16,y
	dey
	bpl 12b
13:	lda p
	sta vlast
	lda p+1
	sta vlast+1
	lda stb
	BANK
	jmp 4f
3:	jsr same
4:	lsr fl
	bcc 5f
	jsr loads
5:	lsr fl
	bcc 6f
	jsr heap
6:	lsr fl
	bcc 8f
	ldy #0
	lda (stp),y
	sta n
	jsr one
7:	ldy #0
	lda (stp),y
	tax
	iny
	lda (stp),y
	sta 0,x
	jsr one
	jsr one
	dec n
	bne 7b
8:	lsr fl
	bcs 9f
	rts
9:	ldy #0
	lda (stp),y
	bpl 10f
	jmp one
10:	tax
	iny
	lda (stp),y
	cmp #2
	bcs 11f
	cmp #1
	beq 14f
	iny
	lda (stp),y
	sta slo,x
	iny
	lda (stp),y
	sta shi,x
	iny
	lda (stp),y
	sta sxx,x
	iny
	lda (stp),y
	sta syy,x
	clc
	lda stp
	adc #6
	sta stp
	bcc 9b
	inc stp+1
	bne 9b
14:	lda #0
	sta shi,x
	beq 15f
11:	pha			; a small move
	and #15
	clc
	adc syy,x
	sec
	sbc #8
	sta syy,x
	pla
	lsr
	lsr
	lsr
	lsr
	clc
	adc sxx,x
	sec
	sbc #8
	sta sxx,x
15:	clc
	lda stp
	adc #2
	sta stp
	bcc 9b
	inc stp+1
	bne 9b
same:	lda vlast+1
	beq 3f
	sta p+1
	lda vlast
	sta p
	lda hdrb
	BANK
	ldy #13
	lda vb
	and #8
	bne 2f
1:	lda (p),y
	sta vecram,y
	dey
	bpl 1b
	bmi 4f
2:	lda (p),y
	sta vecram+16,y
	dey
	bpl 2b
4:	lda stb
	BANK
3:	rts
; all slots into the object lists of set vb
draw:	ldx #13
1:	lda zbeg,x
	sta zpos,x
	dex
	bpl 1b
	lda #0
	sta w
	ldx #0
slot:	ldy shi,x
	bne 1f
	jmp nexts
1:	bpl 2f
	jmp small
2:	sty p+1
	lda slo,x
	sta p
	lda sxx,x
	sta bx
	lda syy,x
	sta by
	stx sx_
	ldy #0
	lda (p),y
	sta n
rec:	iny
	lda (p),y
	sta e0
	iny
	lda (p),y
	sta e1
	iny
	lda (p),y
	sta e2
	iny
	clc
	lda (p),y
	adc bx
	sta e3
	iny
	clc
	lda (p),y
	adc by
	sty yy
placed:
	sec
	sbc #8
	bcc nextr
	tay
	and #15
	sta fl
	tya
	lsr
	lsr
	lsr
	lsr
	tax
	beq low
	cpx #15
	bcs nextr
	lda zhi-1,x		; the strip above
	ora vb
	sta w+1
	ldy zpos-1,x
	tya
	and #127
	cmp #124
	bcs low		; a full strip
	lda e0
	sta (w),y
	iny
	lda e1
	sta (w),y
	iny
	lda e2
	clc
	adc fl
	sta (w),y
	iny
	lda e3
	sta (w),y
	iny
	sty zpos-1,x
low:	lda fl
	beq nextr
	cpx #14
	bcs nextr
	lda zhi,x
	ora vb
	sta w+1
	ldy zpos,x
	tya
	and #127
	cmp #124
	bcs nextr
	lda e0
	sta (w),y
	iny
	lda e1
	sta (w),y
	iny
	lda e2
	clc
	adc fl
	sec
	sbc #16
	sta (w),y
	iny
	lda e3
	sta (w),y
	iny
	sty zpos,x
nextr:	ldy yy
	dec n
	beq 1f
	jmp rec
1:	ldx sx_
nexts:	inx
	cpx nslots
	beq 1f
	jmp slot
1:
	ldx #13
9:	lda zhi,x
	ora vb
	sta w+1
	ldy zpos,x
	iny
	lda #0
	sta (w),y
	dex
	bpl 9b
	rts
	.section .bss,"aw",@nobits
vlast:	.zero 2
	.globl vlast
	.section .text,"ax",@progbits
; a small picture of one strip, palette 7: the slot says all
small:	stx sx_
	tya
	and #0xE0
	sta e2
	tya
	and #15
	eor #0xFF
	sta e1
	lda slo,x
	sta e0
	lda sxx,x
	sta e3
	lda #1
	sta n
	lda syy,x
	jmp placed
sparks_move:
	ldx #NB-1
1:	lda life,x
	beq 8f
	dec life,x
	clc
	lda xl,x
	adc vxl,x
	sta xl,x
	lda xh,x
	adc vxh,x
	sta xh,x
	clc
	lda yl,x
	adc vyl,x
	sta yl,x
	lda yh,x
	adc vyh,x
	sta yh,x
	ldy #0
	lda fall_
	bpl 2f
	dey
2:	clc
	adc vyl,x
	sta vyl,x
	tya
	adc vyh,x
	sta vyh,x
	lda yh,x
	cmp #215
	bcc 4f
	lda bounce_
	beq 3f
	lda vyh,x
	bmi 3f
	lsr
	sta vyh,x
	ror vyl,x
	sec
	lda #0
	sbc vyl,x
	sta vyl,x
	lda #0
	sbc vyh,x
	sta vyh,x
	jmp 4f
3:	lda #0
	sta life,x
4:	lda xh,x
	cmp #159
	bcc 8f
	lda #0
	sta life,x
8:	dex
	bmi 9f
	jmp 1b
9:	rts
zbeg = 0x1FD0		; where the figures begin in the list of each strip
zlo:	.byte 0,128,0,128,0,128,0,128,0,128,0,128,0,128
zhi:	.byte 0,0,1,1,2,2,3,3,4,4,5,5,6,6
	.section .vec,"a",@progbits
	.byte 0xFF,0xC7
	.short nmi,start,irq
