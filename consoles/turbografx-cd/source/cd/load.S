; load.S : one sector, started at 0x4000 by the start file or by the console's system card. It moves out of the way and loads the game
#include "disc.h"
	.set to_,0x20
	.set ord_,0x2030
	.set bank_,0x22
	.set left_,0x23
	.section .text,"ax",@progbits
	.global _start
_start:	sei
	csh
	cld
	lda #0xff
	tam #1
	lda #0xf8
	tam #2
	.byte 0x73		; tii
	.short 0x4000,0x2800,0x800
	jmp here
here:	ldx #0xff
	txs
	lda #7
	sta 0x1402
	lda 0x200
	st0 #5
	st1 #0
	st2 #0
	stz 0x1802
	lda #BASE		; is there memory where the game goes?
	tam #8
	lda #0x5a
	sta 0x6000
	eor #0xff
	sta 0x6001
	lda 0x6000
	cmp #0x5a
	bne nomem
again:	jsr .Lready
	lda #8
	sta ord_
	lda #((DATA+3)>>16)
	sta ord_+1
	lda #(((DATA+3)>>8)&255)
	sta ord_+2
	lda #((DATA+3)&255)
	sta ord_+3
	lda #(BANKS*4)
	sta ord_+4
	stz ord_+5
	jsr .Lorder
	stz mos8(to_)
	lda #BASE
	sta mos8(bank_)
	lda #(BANKS*4)
	sta mos8(left_)
1:	lda mos8(bank_)
	tam #8
	lda #0x60
	sta mos8(to_+1)
2:	jsr .Lsector
	bcs bad
	dec mos8(left_)
	beq 3f
	lda mos8(to_+1)
	cmp #0x80
	bne 2b
	inc mos8(bank_)
	bra 1b
3:	jsr .Lend
	cmp #0
	bne again
	lda #BASE
	tam #128
	jmp (0xfffe)
bad:	jsr .Lend
	bra again
nomem:	stz 0x402		; red: the memory of the Super CD-ROM is missing
	stz 0x403
	lda #0x38
	sta 0x404
	stz 0x405
	st0 #5
	st1 #0x80
	st2 #0
	bra .
#include "cd.inc"
