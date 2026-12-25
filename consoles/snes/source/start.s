; start.s : start of the program, interrupts, and what has to run from work RAM because the Super FX chip has the ROM
	.global _start, now, tick, njob, jobp, jobs, gmode, sound_code, sound_size
	.section .start,"ax",@progbits
_start:	sei
	ldx #0xff
	txs			; still in the old mode: the stack is in page 1
	clc
	xce
	sep #0x30
	cld
	stz 0x4200
	lda #0x80
	sta 0x2100
	stz 0x420b
	stz 0x420c
	stz 0x420d
	stz 0x2181		; clear the work RAM
	stz 0x2182
	stz 0x2183
	lda #8
	sta 0x4300
	lda #0x80
	sta 0x4301
	lda #<zero
	sta 0x4302
	lda #>zero
	sta 0x4303
	stz 0x4304
	stz 0x4305
	stz 0x4306
	lda #1
	sta 0x420b
	sta 0x420b
	lda #<__ram_run		; what the program reads and the interrupt: into the low work RAM
	sta 0x2181
	lda #>__ram_run
	sta 0x2182
	stz 0x4300
	lda #<__ram_load
	sta 0x4302
	lda #>__ram_load
	sta 0x4303
	lda #<__ram_size
	sta 0x4305
	lda #>__ram_size
	sta 0x4306
	lda #1
	sta 0x420b
	stz 0x2181		; the whole program to 7F:8000. There it runs while the Super FX chip has the ROM
	lda #0x80
	sta 0x2182
	lda #1
	sta 0x2183
	stz 0x4302
	lda #0x80
	sta 0x4303
	stz 0x4305
	lda #0x80
	sta 0x4306
	lda #1
	sta 0x420b
	ldx #7
2:	lda jumps,x
	sta 0x0108,x
	dex
	bpl 2b
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	cli
	.byte 0x5c		; long jump
	.short 3f
	.byte 0x7f
3:	jsr main
4:	bra 4b
jumps:	jmp nmi
	.byte 0
	jmp irq
	.byte 0
zero:	.byte 0,0
sound_size: .short sound_end-sound_code
sound_code: .incbin "sound.bin"
sound_end:


; void obj(int x, int y, unsigned what, unsigned char large) : one more sprite, if it can be seen. x in a and x, y in __rc2, what in __rc4, large in __rc6. Everything 16 bits wide
	.global obj, obj_end, oam, oat, oend, ohigh
obj:	sta mos8(__rc8)
	stx mos8(__rc9)
	rep #0x30
obj16:
	lda mos8(__rc8)
	clc
	adc mos16(k31)
	cmp mos16(k287)
	bcs 9f
	lda mos8(__rc2)
	adc mos16(k31)
	cmp mos16(k255)
	bcs 9f
	ldx mos16(oat)
	cpx mos16(oend)
	bcs 9f
	lda mos8(__rc2)
	dec
	xba
	and mos16(kff00)
	sta mos8(__rc2)
	lda mos8(__rc8)
	and mos16(kff)
	ora mos8(__rc2)
	sta mos16(oam),x
	lda mos8(__rc4)
	sta mos16(oam+2),x
	inx
	inx
	inx
	inx
	stx mos16(oat)
	lda mos8(__rc8)		; the two bits of the second table: left of the edge, large
	asl
	ror mos16(high)
	lsr mos8(__rc6)
	ror mos16(high)
	txa
	and mos16(k31)
	bne 9f
	txa
	lsr
	lsr
	lsr
	lsr
	tax
	lda mos16(high)
	sta mos16(ohigh-2),x
9:	sep #0x30
	rts
; void folk(unsigned char k) : one step for the figures of CROWD. They fall, jump, run, and push the one that is k further on
	.global folk, folk_n
folk:	rep #0x30
	and mos16(kff)
	sta mos8(__rc10)
	ldy mos16(k0)
1:	tya
	asl
	tax
	lda vx,y
	and mos16(kff)
	eor mos16(k80)
	sec
	sbc mos16(k80)
	clc
	adc ax,x
	clc
	adc mos16(k32)
	bpl 2f
	lda mos16(k288)
2:	cmp mos16(k289)
	bcc 3f
	lda mos16(k0)
3:	sec
	sbc mos16(k32)
	sta ax,x
	lda vy,y
	and mos16(kff)
	eor mos16(k80)
	sec
	sbc mos16(k80)
	clc
	adc mos16(k4)
	sta mos8(__rc12)
	clc
	adc ay,x
	sta mos8(__rc14)
	txa
	and mos16(k6)
	tax
	lda mos8(__rc14)
	cmp floors,x
	bcc 4f
	lda floors,x
	sta mos8(__rc14)
	lda timer,y
	sty mos8(__rc12)
	adc mos8(__rc12)
	and mos16(k31)
	eor mos16(kffff)
	sec
	sbc mos16(k28)
	sta mos8(__rc12)
4:	tya
	asl
	tax
	lda mos8(__rc14)
	sta ay,x
	sep #0x20
	lda mos8(__rc12)
	sta vy,y
	lda timer,y
	inc
	sta timer,y
	lda hit,y
	beq 5f
	dec
	sta hit,y
	rep #0x20
	bra 9f
5:	rep #0x20
	tya
	clc
	adc mos8(__rc10)
	cmp mos16(folk_n)
	bcc 6f
	sbc mos16(folk_n)
6:	sta mos8(__rc12)
	asl
	stx mos8(__rc14)
	tax
	lda ax,x
	ldx mos8(__rc14)
	sec
	sbc ax,x
	clc
	adc mos16(k12)
	cmp mos16(k25)
	bcs 9f
	lda mos8(__rc12)
	asl
	tax
	lda ay,x
	ldx mos8(__rc14)
	sec
	sbc ay,x
	clc
	adc mos16(k100)
	cmp mos16(k201)
	bcs 9f
	ldx mos8(__rc12)
	sep #0x20
	lda hit,x
	bne 8f
	lda #15
	sta hit,x
	sta hit,y
	lda vx,x
	pha
	lda vx,y
	sta vx,x
	pla
	sta vx,y
	txa
	and #7
	bne 8f
	inc noisy
8:	rep #0x20
9:	iny
	cpy mos16(folk_n)
	bcs 7f
	brl 1b
7:	sep #0x30
	rts
obj_end: rep #0x30
1:	ldx mos16(oat)
	cpx mos16(oend)
	bcs 9f
	lda mos16(kf000)
	sta mos16(oam),x
	inx
	inx
	inx
	inx
	stx mos16(oat)
	lsr mos16(high)
	lsr mos16(high)
	txa
	and mos16(k31)
	bne 1b
	txa
	lsr
	lsr
	lsr
	lsr
	tax
	lda mos16(high)
	sta mos16(ohigh-2),x
	bra 1b
9:	sep #0x30
	rts

now:	ldx tick+1
	lda tick
	cpx tick+1
	bne now
	rts
	.section .ramcode,"ax",@progbits
nmi:	rep #0x30
	pha
	phx
	phy
	inc mos16(tick)
	lda mos16(njob)
	bne 1f
	brl 9f
1:	sep #0x20
	stz 0x303a		; the Super FX chip rests while its work RAM is read
	lda #0x80
	sta 0x2115
	rep #0x20
	ldx mos16(jobp)
	ldy mos16(jobs+6),x		; what to change first: address of the sprites, of their second table, number of registers, then register and value
	beq 5f
	stz 0x2102
	lda mos16(k0400)
	sta 0x4370
	lda 0,y
	sta 0x4372
	lda mos16(k512)
	sta 0x4375
	sep #0x20
	lda 5,y
	sta 0x4374
	lda #0x80
	sta 0x420b
	rep #0x20
	lda 2,y
	sta 0x4372
	lda mos16(k32)
	sta 0x4375
	sep #0x20
	lda #0x80
	sta 0x420b
	lda 4,y
2:	beq 4f
	pha
	ldx 6,y
	lda 8,y
	sta 0,x
	iny
	iny
	iny
	pla
	dec
	bra 2b
4:	rep #0x20
	ldx mos16(jobp)
5:	lda mos16(jobs+4),x
	beq 6f
	sta 0x4375
	cmp mos16(k6000)	; more than fits between two pictures: dark for the first lines, which are empty in this scene
	bcc 7f
	sep #0x20
	lda #0x80
	sta 0x2100
	rep #0x20
7:
	lda mos16(jobs),x
	sta 0x2116
	lda mos16(k1801)
	sta 0x4370
	lda mos16(jobs+2),x
	sta 0x4372
	sep #0x20
	lda #0x70
	sta 0x4374
	lda #0x80
	sta 0x420b
	lda #15
	sta 0x2100
	rep #0x20
6:	txa
	clc
	adc mos16(k8)
	sta mos16(jobp)
	dec mos16(njob)
	sep #0x20
	lda mos16(gmode)
	sta 0x303a
	rep #0x20
9:	sep #0x20
	lda 0x4210
	rep #0x20
	ply
	plx
	pla
irq:	rti
	.section .rodata.k,"a",@progbits
k31:	.short 31
k287:	.short 287
k255:	.short 255
k512:	.short 512
kff:	.short 0xff
kff00:	.short 0xff00
kf000:	.short 0xf000
k0:	.short 0
k4:	.short 4
k6:	.short 6
k12:	.short 12
k25:	.short 25
k28:	.short 28
k80:	.short 0x80
k100:	.short 100
k201:	.short 201
k288:	.short 288
k289:	.short 289
kffff:	.short 0xffff
floors:	.short 656,976,1296,1616
folk_n:	.short 100
k32:	.short 32
k8:	.short 8
k6000:	.short 6000
k0400:	.short 0x0400
k1801:	.short 0x1801
	.section .bss.tick,"aw",@nobits
tick:	.zero 2
njob:	.zero 2
jobp:	.zero 2
jobs:	.zero 32
gmode:	.zero 1
	.section .bss.oam,"aw",@nobits
oam:	.zero 1024
	.zero 2
ohigh:	.zero 64
oat:	.zero 2
oend:	.zero 2
high:	.zero 2
