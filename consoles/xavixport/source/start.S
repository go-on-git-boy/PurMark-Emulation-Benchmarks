; start.S : beginning of the program and the interrupt of every line. XaviXPORT; the program lies in the last 32 KB of the cartridge's first 64
	.section .zp.bss,"aw",@nobits
	.global tick,line_
tick:	.space 2
line_:	.space 1
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	cld
	ldx #0xff
	txs
	lda #0
	sta 0x6ff8
	sta 0xff
	tax
1:	sta 0,x			; clear the memory, not the two bank registers
	inx
	cpx #0xfe
	bne 1b
	ldx #0
	tay
	sta 2
	lda #2
	sta 3
	ldx #0x3e
	lda #0
2:	sta (2),y
	iny
	bne 2b
	inc 3
	dex
	bne 2b
	stx 3
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	ldx #0
3:	lda __data_load,x
	sta __data_run,x
	inx
	bne 3b
	jmp main
; the interrupt lies in the memory because its addresses change: line_ is the next line; both values for it, then the next interrupt in it
	.section .data.irq,"aw",@progbits
	.global irq,irq_a,irq_b,irq_c
irq:	pha
	txa
	pha
	ldx mos8(line_)
irq_a:	lda 0x2a00,x
	sta 0x6fcc
irq_b:	lda 0x2b00,x
	sta 0x6fce
irq_c:	cpx #232
	beq 1f
	stx 0x6ffb
	inx
	stx mos8(line_)
2:	lda #0x70
	sta 0x6ff8
	pla
	tax
	pla
	rti
1:	lda #0x28		; the line at the bottom: a layer of its own
	sta 0x6fc8
	lda #0x29
	sta 0x6fc9
	lda #6
	sta 0x6fcb
	lda #0
	sta 0x6fcc
	sta 0x6fd7
	lda #24
	sta 0x6fcd
	lda #0x0f
	sta 0x6fce
	lda #0x81
	sta 0x6fcf
	bne 2b
	.section .vec,"a",@progbits
	.short nmi_c,_start,irq
