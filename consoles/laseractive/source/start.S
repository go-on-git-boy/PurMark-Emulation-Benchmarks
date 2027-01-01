; start.S : start of the program, the interrupt of the picture chip, copying to the picture memory
	.section .start,"ax",@progbits
	.global _start
_start:	sei
	csh
	cld
	lda #0xff
	tam #1
	lda #0xf8
	tam #2
	ldx #0xff
	txs
	lda #1
	tam #16
	inc
	tam #32
	inc
	tam #64
	stz 0x2000
	.byte 0x73		; tii: clear the memory
	.short 0x2000,0x2001,0x1fff
	lda #<__stack
	sta __rc0
	lda #>__stack
	sta __rc1
	ldx #0
1:	lda __data_load,x
	sta __data_run,x
	inx
	cpx #<__data_size
	bne 1b
	stz 0x0c01
	lda #5
	sta 0x1402
	stz 0x1403
	lda 0x200
	jmp main
	.global copy		; from: __rc2/3, how many: a, x
copy:	sta .Lt+5
	stx .Lt+6
	lda __rc2
	sta .Lt+1
	lda __rc3
	sta .Lt+2
	jmp .Lt
	.section .data.ramcode,"awx",@progbits
.Lt:	.byte 0xe3		; tia
	.short 0x1111,0x202,0x1111
	rts
	.section .start,"ax",@progbits
irq1:	pha
	lda 0x200
	and #4
	beq 9f
	lda #>9f		; the C part is an interrupt function of its own and ends with rti
	pha
	lda #<9f
	pha
	php
	jmp line_c
9:	pla
	rti
irq2:
timer:	sta 0x1403
	rti
	.section .vec,"a",@progbits
	.short irq2,irq1,timer,_start,_start
