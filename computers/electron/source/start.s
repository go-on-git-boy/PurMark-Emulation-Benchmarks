; start.s : Acorn Electron, cartridge of two halves. The first half is the program, the second one goes to the memory
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf, __BSS_RUN__, __BSS_SIZE__, __LOW_RUN__
	.export _copy_out, __STARTUP__ : absolute = 1
	.exportzp _top, _low
	.segment "ZEROPAGE"
page:	.res 1
_top:	.res 2			; the colours of the upper part of the screen, and of the lower one, as the ULA wants them
_low:	.res 2
	.segment "START"
	.byte 0,0,0		; no language
	jmp service
	.byte $82
	.byte <(copyr-$8000)
	.byte 1
	.byte "BENCHMARK"
copyr:	.byte 0,"(C) SEE LICENSE",0
service: cmp #1			; the first call after a reset: from here on the computer is ours
	beq :+
	rts
:	sei
	cld
	stx page
	ldx #$ff
	txs
	stx $FE05		; old requests away, all of them
	lda page
	sta $FE05
	lda #0
	sta $FE00
	ldx #movend-mover-1
@m:	lda mover,x
	sta $0100,x
	dex
	bpl @m
	jsr $0100
	lda #<__LOW_RUN__
	sta ptr1
	lda #>__LOW_RUN__
	sta ptr1+1
	ldx #>(__BSS_RUN__+__BSS_SIZE__-__LOW_RUN__+255)
	ldy #0
	tya
@z:	sta (ptr1),y
	iny
	bne @z
	inc ptr1+1
	dex
	bne @z
	lda #<$5800		; the stack of C
	sta sp
	lda #>$5800
	sta sp+1
	lda #<irq
	sta $0204
	lda #>irq
	sta $0205
	jsr _draw_init
	jsr _setup
	lda #$0C		; at the end of the picture and at its line 100
	sta $FE00
	cli
	jmp _main_
mover:	lda page		; runs at 0100: 20 KB of the other half to the memory from 0400 on
	eor #1
	sta $FE05
	lda #$10
	sta ptr1
	lda #$80
	sta ptr1+1
	lda #0
	sta ptr2
	lda #4
	sta ptr2+1
	ldy #0
	ldx #$3F
:	lda (ptr1),y
	sta (ptr2),y
	iny
	bne :-
	inc ptr1+1
	inc ptr2+1
	dex
	bne :-
	lda page
	sta $FE05
	rts
movend:
irq:	txa			; the ROM has left A at FC
	pha
	tya
	pha
	cld
	lda $FE00
	and #8
	beq @e
	lda _low
	sta $FE08
	lda _low+1
	sta $FE09
	lda page
	ora #$20
	sta $FE05
	bne @r
@e:	lda _top
	sta $FE08
	lda _top+1
	sta $FE09
	lda page
	ora #$10
	sta $FE05
	jsr ticking
@r:	pla
	tay
	pla
	tax
	lda $FC
	rti
	.code
_copy_out: ldx #0
	ldy #0
@c:	.repeat LINES,I
	lda _buf+I*STRIDE,x
	sta $5800+320*(4+I/8)+48+(I .mod 8),y
	.endrep
	tya
	clc
	adc #8
	tay
	inx
	cpx #STRIDE
	beq @r
	jmp @c
@r:	rts
