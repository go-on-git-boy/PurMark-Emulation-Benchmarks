; start.s : start of the program, interrupts, and what has to run from work RAM because the Super FX chip has the ROM
	.global _start, now, gsu_run, tick, cut, sound_code, sound_size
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
	ldx #0
1:	lda __ram_load,x
	sta __ram_run,x
	inx
	cpx #<__ram_size
	bne 1b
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
	jsr main
3:	bra 3b
jumps:	jmp nmi
	.byte 0
	jmp irq
	.byte 0
zero:	.byte 0,0
sound_size: .short sound_end-sound_code
sound_code: .incbin "sound.bin"
sound_end:


; void obj(int x, int y, unsigned what, unsigned char large) : one more sprite, if it can be seen. x in a and x, y in __rc2, what in __rc4, large in __rc6. Everything 16 bits wide
	.global obj, obj_end, oam, oat
k31:	.short 31
k287:	.short 287
k255:	.short 255
k512:	.short 512
kff:	.short 0xff
kff00:	.short 0xff00
kf000:	.short 0xf000
obj:	sta mos8(__rc8)
	stx mos8(__rc9)
	rep #0x30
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
	cpx mos16(k512)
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
	sta mos16(oam+510),x
9:	sep #0x30
	rts
obj_end: rep #0x30
1:	ldx mos16(oat)
	cpx mos16(k512)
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
	sta mos16(oam+510),x
	bra 1b
9:	sep #0x30
	rts

	.section .ramcode,"ax",@progbits
nmi:	rep #0x20
	pha
	sep #0x20
	lda 0x4210
	inc tick
	bne 1f
	inc tick+1
1:	lda cut
	beq 2f
	lda #0x80
	sta 0x2100
2:	rep #0x20
	pla
	rti
irq:	rep #0x20
	pha
	sep #0x20
	lda 0x4211
	lda #15
	sta 0x2100
	rep #0x20
	pla
	rti
gsu_run: lda gsu_at
	sta 0x301e
	lda gsu_at+1
	sta 0x301f		; it runs
1:	lda 0x3030
	and #0x20
	bne 1b
	lda 0x3031
	stz 0x303a
	rts
now:	ldx tick+1
	lda tick
	cpx tick+1
	bne now
	rts
	.section .bss.tick,"aw",@nobits
tick:	.zero 2
cut:	.zero 1
	.section .bss.oam,"aw",@nobits
oam:	.zero 544
oat:	.zero 2
high:	.zero 2
