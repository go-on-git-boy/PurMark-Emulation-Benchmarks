	.include "machine.inc"
	.ifndef NOFART
NOFART=0
	.endif
FARTF=220
FARTQ=3
	.globl unzx,zs,zd
	.globl ps_y,cp_full,cp_row,ps_n,ps_o,pscroll
	.globl ticks,sound,dx,dy,rx,ry,rdep,rside,ru,stage,bank,start_chips,show,wait,quiet,ray,start,compose,vbihook
	.globl snd_on,msc,mlen,mbase,mfart,mnote,msub,mus,dlptr,mvol
	.globl ev0,ev1,ev2,ev3,evline,evp,preg,pval,cp_src,cp_bg,cp_dst,cp_n
	.section .zp.bss,"aw",@nobits
ticks:	.zero 2
dx:	.zero 2
dy:	.zero 2
rx:	.zero 2
ry:	.zero 2
rdep:	.zero 1
rside:	.zero 1
ru:	.zero 1
cell:	.zero 1
stage:	.zero 1
bank:	.zero 1
cp_src:	.zero 2
cp_bg:	.zero 2
cp_dst:	.zero 2
cp_n:	.zero 1
cp_row:	.zero 1
cp_lo:	.zero 1
cp_old:	.zero 2
cp_full:	.zero 1
ps_n:	.zero 1
ps_o:	.zero 1
ps_y:	.zero 1
zs:	.zero 2
zd:	.zero 2
zm:	.zero 2
zacc:	.zero 1
zv:	.zero 2
zoff:	.zero 2
zlen:	.zero 2
snd_on:	.zero 1
msc:	.zero 2
mlen:	.zero 2
mbase:	.zero 1
mfart:	.zero 1
mnote:	.zero 1
msub:	.zero 1
mvol:	.zero 1
dlptr:	.zero 4
	.section .text,"ax",@progbits
start:	sei
	cld
	lda #0
	sta NMIEN
	sta DMACTL
	sta IRQEN
	ldx #0xFF
	txs
	ldx #ZPFREE
.La53:	sta 0,x
	inx
	bne .La53
	ldx #0
.La57:	sta 0x0500,x
	sta 0x0600,x
	sta 0x0700,x
	inx
	bne .La57
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc0+1
	jmp main
start_chips:
	ldx #0
	txa
.La70:	sta GTIA,x
	inx
	cpx #0x1D
	bne .La70
	lda #0x0C
	sta CHBASE
	lda #2
	sta CHACTL
	lda #0
	sta HSCROL
	sta VSCROL
	lda #3
	sta POKEY+15		;  sound on
	lda #0
	sta POKEY+8
	lda #<vbi
	sta VBIV
	lda #>vbi
	sta VBIV+1
	lda #<dli
	sta DLIV
	lda #>dli
	sta DLIV+1
	lda #0x40
	sta NMIEN
	rts
show:	sta DLISTL
	stx DLISTL+1
	rts
wait:	lda ticks
.La100:	cmp ticks
	beq .La100
	rts

;  every picture: the first colours, the first figures, the counter, the sound (in C)
vbi:
	.if SAVE
	pha
	txa
	pha
	tya
	pha
	.endif
	cld
	ldx #0
	lda bank
	beq 0f
	ldx #2
0:	lda dlptr,x
	sta DLISTL
	lda dlptr+1,x
	sta DLISTL+1
	ldx bank
	stx stage
	lda ev0,x
	sta COLBK
	lda ev1,x
	sta COLPF0
	lda ev2,x
	sta COLPF1
	lda ev3,x
	sta COLPF2
	ldy evp,x		;  what the figures are at the top
1:	lda preg,y
	bmi 2f
	tax
	lda pval,y
	sta GTIA,x
	iny
	bne 1b
2:	inc stage
	inc ticks
	bne 3f
	inc ticks+1
3:	jsr sound
	pla
	tay
	pla
	tax
	pla
	rti
;  at a line: four colours, then whatever changes for the figures
sound:
	lda snd_on
	bne 1f
	rts
1:	inc msc
	bne 2f
	inc msc+1
;  volume: comes in over the first frames and goes out over the last
2:	lda msc+1
	bne 3f
	lda msc
	lsr
	lsr
	cmp mbase
	bcc 4f
3:	sec
	lda mlen
	sbc msc
	tax
	lda mlen+1
	sbc msc+1
	bcc 5f		; past the end
	bne 6f
	txa
	lsr
	lsr
	cmp mbase
	bcc 4f
6:	lda mbase
	jmp 4f
5:	lda #0
4:	sta mvol
;  the note
	ldx mnote
	lda mus,x
	sta POKEY+0
	beq 1f
	lda mvol
	ora #0xA0
1:	sta POKEY+1
	lda mus+128,x
	sta POKEY+2
	beq 1f
	lda mvol
	ora #0xA0
1:	sta POKEY+3
	lda mus+256,x
	sta POKEY+4
	beq 1f
	lda mvol
	ora #0xA0
1:	sta POKEY+5
;  noise: farts of the CROWD where the jokes are, else a short drum on every fourth note
	lda mfart
	beq 4f
	ldx #0
1:	lda msc+1
	cmp farts+1,x
	bcc 3f
	bne 2f
	lda msc
	cmp farts,x
	bcc 3f
2:	lda msc+1
	cmp farts+3,x
	bcc 7f
	bne 3f
	lda msc
	cmp farts+2,x
	bcc 7f
3:	inx
	inx
	inx
	inx
	cpx #20
	bne 1b
	jmp 4f
7:
	.if NOFART
	jmp 4f
	.endif
	lda #FARTF
	sta POKEY+6
	lda mvol
	beq 8f
	sec
	sbc #FARTQ
	bcs 9f
8:	lda #0
9:	ora #0x80
	sta POKEY+7
	jmp 5f
4:	lda #8
	sta POKEY+6
	lda mnote
	and #3
	bne 6f
	lda msub
	cmp #2
	bcs 6f
	lda mvol
	sec
	sbc #2
	bcc 6f
	sta POKEY+7
	ora #0x80
	sta POKEY+7
	jmp 5f
6:	lda #0
	sta POKEY+7
5:	inc msub
	lda msub
	cmp #5
	bcc 1f
	lda #0
	sta msub
	inc mnote
	bpl 1f
	lda #0
	sta mnote
1:	rts
; unpack from zs to zd (our own packing, see lz.py)
unzx:	lda #0x80		;  the bit buffer: a marker says when it is empty
	sta zacc
	lda #1
	sta zoff
	lda #0
	sta zoff+1
.Lafter_copy:
	jsr zbit
	bcs .Lnew
	jsr zgamma		;  literals
.Llit:	ldy #0
	lda (zs),y
	sta (zd),y
	inc zs
	bne 1f
	inc zs+1
1:	inc zd
	bne 2f
	inc zd+1
2:	jsr zdec
	bne .Llit
	jsr zbit
	bcs .Lnew
	jsr zgamma		;  from the last offset again
	jsr zcopy
	jmp .Lafter_copy
.Lnew:	jsr zgamma
	lda zlen+1
	beq 1f
	rts			;  256: the end
1:	ldx zlen
	dex
	stx zoff+1
	jsr zgetb
	sta zoff
	jsr zgamma
	inc zlen
	bne 2f
	inc zlen+1
2:	jsr zcopy
	jmp .Lafter_copy
zcopy:	sec
	lda zd
	sbc zoff
	sta zm
	lda zd+1
	sbc zoff+1
	sta zm+1
1:	ldy #0
	lda (zm),y
	sta (zd),y
	inc zm
	bne 2f
	inc zm+1
2:	inc zd
	bne 3f
	inc zd+1
3:	jsr zdec
	bne 1b
	rts
zdec:	lda zlen		;  one less; zero flag when none is left
	bne 1f
	dec zlen+1
1:	dec zlen
	lda zlen
	ora zlen+1
	rts
zgetb:	ldy #0
	lda (zs),y
	inc zs
	bne 1f
	inc zs+1
1:	rts
zbit:	asl zacc
	bne 1f
	jsr zgetb
	sec
	rol
	sta zacc
1:	rts
zgamma:	lda #1
	sta zlen
	lda #0
	sta zlen+1
1:	jsr zbit
	bcs 2f
	jsr zbit
	rol zlen
	rol zlen+1
	jmp 1b
2:	rts
dli:	pha
	txa
	pha
	tya
	pha
	ldx stage
	inc stage
	lda ev0,x
	ldy ev1,x
	sta WSYNC
	sta COLBK
	sty COLPF0
	lda ev2,x
	sta COLPF1
	lda ev3,x
	sta COLPF2
	ldy evp,x
1:	lda preg,y
	bmi 2f
	tax
	lda pval,y
	sta GTIA,x
	iny
	bne 1b
2:	pla
	tay
	pla
	tax
	pla
	rti
;  cp_n lines of 8 bytes: what is behind (cp_bg) with the chain (cp_src) over it, to cp_dst, 40 bytes a line
compose:
	ldx cp_row		;  only the bytes that differ from what stood here four strip lines before
	lda 0x0B00,x
	beq 9f
	tax
	and #15
	sta cp_lo
	txa
	lsr
	lsr
	lsr
	lsr
	tay
	sec
	lda cp_src
	sbc #32
	sta cp_old
	lda cp_src+1
	sbc #0
	sta cp_old+1
	lda cp_row
	cmp #4
	bcs 1f
	clc			;  the strip goes round: 192 lines of 8 before is 1536 further on
	lda cp_old+1
	adc #6
	sta cp_old+1
1:	dey
	lda (cp_src),y
	cmp (cp_old),y
	bne 7f
	ldx cp_full
	beq 8f
7:	tax
	lda (cp_bg),y
	and masktab,x
	ora outtab,x
	sta (cp_dst),y
8:	cpy cp_lo
	bne 1b
9:	inc cp_row
	clc
	lda cp_src
	adc #8
	sta cp_src
	bcc 2f
	inc cp_src+1
2:	clc
	lda cp_bg
	adc #8
	sta cp_bg
	bcc 3f
	inc cp_bg+1
3:	clc
	lda cp_dst
	adc #40
	sta cp_dst
	bcc 4f
	inc cp_dst+1
4:	dec cp_n
	bne compose
	rts
;  the two players of the chain, turned by ps_o lines (STRIPP at 1E80, players at 0C20 and 0D20)
pscroll:		;  ps_n lines from screen line ps_y on, showing the strip from row ps_o on
	ldx ps_o
	ldy ps_y
1:	lda 0x1E80,x
	sta 0x0C20,y
	lda 0x1F40,x
	sta 0x0D20,y
	iny
	inx
	cpx #192
	bne 2f
	ldx #0
2:	dec ps_n
	bne 1b
	rts
quiet:	lda #0
	ldx #8
.La196:	sta POKEY,x
	dex
	bpl .La196
	rts
ray:	lda ry+1
	and #0xF0
	sta cell
	ldx #0
1:	inx
	clc
	lda rx
	adc dx
	sta rx
	lda rx+1
	adc dx+1
	sta rx+1
	ora cell
	tay
	lda maze,y
	bne 3f
	clc
	lda ry
	adc dy
	sta ry
	lda ry+1
	adc dy+1
	sta ry+1
	and #0xF0
	sta cell
	ora rx+1
	tay
	lda maze,y
	beq 1b
	ldy #1
	cmp #1
	beq 2f
	ldy #3
2:	sty rside
	stx rdep
	lda rx
	lsr
	lsr
	lsr
	lsr
	sta ru
	rts
3:	ldy #0
	cmp #1
	beq 4f
	ldy #2
4:	sty rside
	stx rdep
	lda ry+1
	and #15
	sta ru
	rts
	.section .rodata,"a",@progbits
farts:	.short 18,64, 138,188, 228,256, 378,403, 534,550
masktab:
	.byte 255,252,252,252,243,240,240,240,243,240,240,240,243,240,240,240,207,204,204,204,195,192,192,192,195,192,192,192,195,192,192,192,207,204,204,204,195,192,192,192,195,192,192,192,195,192,192,192,207,204,204,204,195,192,192,192,195,192,192,192,195,192,192,192,63,60,60,60,51,48,48,48,51,48,48,48,51,48,48,48,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,63,60,60,60,51,48,48,48,51,48,48,48,51,48,48,48,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,63,60,60,60,51,48,48,48,51,48,48,48,51,48,48,48,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0,15,12,12,12,3,0,0,0,3,0,0,0,3,0,0,0
outtab:
	.byte 0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,16,17,16,16,20,21,20,20,16,17,16,16,16,17,16,16,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,64,65,64,64,68,69,68,68,64,65,64,64,64,65,64,64,80,81,80,80,84,85,84,84,80,81,80,80,80,81,80,80,64,65,64,64,68,69,68,68,64,65,64,64,64,65,64,64,64,65,64,64,68,69,68,68,64,65,64,64,64,65,64,64,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,16,17,16,16,20,21,20,20,16,17,16,16,16,17,16,16,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,16,17,16,16,20,21,20,20,16,17,16,16,16,17,16,16,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0,0,1,0,0,4,5,4,4,0,1,0,0,0,1,0,0
; the last bytes of the cartridge. FF at BFFD: start at once, without the console's own title
	.section .vec,"a",@progbits
	.zero 21
	.byte 0xFF
	.short start
