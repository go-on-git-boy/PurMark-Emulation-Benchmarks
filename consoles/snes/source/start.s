; start.s : start of the program, interrupts, and what has to run from work RAM because the Super FX chip has the ROM
	.global _start, now, tick, njob, jobout, gmode, wm, sound, sbuf, mbank, maddr, mleft, mslot, fx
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
	sep #0x20
	stz 0x303a		; the Super FX chip rests while its work RAM and the ROM are read
	rep #0x20
	lda mos16(sbuf)		; the sound of this picture was made ready in the last one
	sta 0x4362
	lda mos16(njob)
	bne 1f
	brl 9f
1:	sep #0x20
	lda #0x80
	sta 0x2100
	sta 0x2115
	lda #0x70
	sta 0x4374
	rep #0x20
	stz 0x2102
	lda mos16(k0400)
	sta 0x4370
	lda mos16(jobout)	; sprites and their second table
	sta 0x4372
	lda mos16(k544)
	sta 0x4375
	sep #0x20
	lda #0x80
	sta 0x420b
	rep #0x20
	ldy mos16(jobout)	; the registers: how many, then address and value
	sep #0x20
	lda 0x6220,y
2:	beq 4f
	pha
	ldx 0x6222,y
	lda 0x6224,y
	sta 0,x
	iny
	iny
	iny
	pla
	dec
	bra 2b
4:	rep #0x20
	lda mos16(k1801)	; pieces of memory: where to (from 0x8000 on: colours), from where, bank, bytes; the last has 0 bytes
	sta 0x4370
	ldy mos16(jobout)
5:	lda 0x6268,y
	beq 6f
	sta 0x4375
	lda 0x6264,y
	sta 0x4372
	lda 0x6262,y
	bmi 7f
	sta 0x2116
	sep #0x20
	lda 0x6266,y
	sta 0x4374
	lda #0x80
	sta 0x420b
	rep #0x20
4:	tya
	clc
	adc mos16(k8)
	tay
	bra 5b
7:	sep #0x20
	sta 0x2121
	lda 0x6266,y
	sta 0x4374
	stz 0x4370
	lda #0x22
	sta 0x4371
	lda #0x80
	sta 0x420b
	rep #0x20
	lda mos16(k1801)
	sta 0x4370
	bra 4b
6:	rep #0x20
stz mos16(njob)
9:	lda mos16(sound)
	beq 8f
	lda mos16(sbuf)		; the next 276 bytes of sound
	eor mos16(flipper)
	sta mos16(sbuf)
	inc
	sta 0x2181
	lda mos16(mleft)
	beq 8f
	lda mos16(k8000)
	sta 0x4370
	lda mos16(maddr)
	sta 0x4372
	clc
	adc mos16(k276)
	sta mos16(maddr)
	lda mos16(k276)
	sta 0x4375
	sep #0x20
	stz 0x2183
	lda mos16(mbank)
	sta 0x4374
	lda #0x80
	sta 0x420b
	lda #255		; last line: where the piece after this one goes, and an effect
	sta 0x2180
	lda mos16(mslot)
	inc
	cmp #40
	bne 3f
	lda #0
3:	sta mos16(mslot)
	sta 0x2180
	lda mos16(fx)
	sta 0x2180
	stz mos16(fx)
	stz 0x2180
	dec mos16(mhere)
	bne 5f
	lda #118
	sta mos16(mhere)
	inc mos16(mbank)
	rep #0x20
	lda mos16(k8000w)
	sta mos16(maddr)
5:	rep #0x20
	dec mos16(mleft)
	lda mos16(wm)
	sta 0x2181
8:	sep #0x20
	lda mos16(gmode)
	sta 0x303a
	lda 0x4210
	rep #0x20
	ply
	plx
	pla
irq:	rti
	.section .rodata.k,"a",@progbits
k544:	.short 544
k276:	.short 276
k8:	.short 8
k0400:	.short 0x0400
k1801:	.short 0x1801
k8000:	.short 0x8000 ; low byte 0: one byte after the other, high byte 80: to 0x2180
k8000w:	.short 0x8000
flipper: .short 0x1D00^0x1E40
	.section .bss.tick,"aw",@nobits
tick:	.zero 2
njob:	.zero 2
jobout:	.zero 2
gmode:	.zero 2
wm:	.zero 2
sound:	.zero 2
sbuf:	.zero 2
mbank:	.zero 1
	.global mhere
mhere:	.zero 1
maddr:	.zero 2
mleft:	.zero 2
mslot:	.zero 1
fx:	.zero 1
