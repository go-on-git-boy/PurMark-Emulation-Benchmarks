; card.S : our own start file, in place of the console's system card. It starts this game's disc and nothing else
#include "disc.h"
	.set to_,0x20
	.set ord_,0x2030
	.section .text,"ax",@progbits
	.global _start
_start:	sei
	csh
	cld
	lda #0xff
	tam #1
	lda #0xf8
	tam #2
	tax
	ldx #0xff
	txs
	lda #0x80
	tam #4
	lda #7
	sta 0x1402
	stz 0x0c01
	lda 0x200
	st0 #5
	st1 #0
	st2 #0
	jsr .Lreset
again:	jsr .Lready
	lda #8
	sta ord_
	lda #((DATA+2)>>16)
	sta ord_+1
	lda #(((DATA+2)>>8)&255)
	sta ord_+2
	lda #((DATA+2)&255)
	sta ord_+3
	lda #1
	sta ord_+4
	stz ord_+5
	jsr .Lorder
	stz mos8(to_)
	lda #0x40
	sta mos8(to_+1)
	jsr .Lsector
	jsr .Lend
	cmp #0
	bne again
	jmp 0x4000
#include "cd.inc"
none:	rti
	.section .vec,"a",@progbits
	.short none,none,none,none,_start
