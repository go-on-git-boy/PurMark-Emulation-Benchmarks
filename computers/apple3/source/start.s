; start.s : Apple III: the memory, the clock, the voice and the copy to the screen. Runs in bank 1 at 2000, started by boot.s
	.include "zeropage.inc"
	.include "size.inc"
	.import _main_, _draw_init, _setup, ticking, _buf
	.import __RAMCODE_LOAD__, __RAMCODE_RUN__, __RAMCODE_SIZE__
	.export _copy_out, _vput, _vline, _vmid, _page, _level, _row_l, _row_h, _H1, __STARTUP__ : absolute = 1
	.exportzp _vd
BANK = $FFEF		; which 32 KB are at 2000
	.segment "ZEROPAGE"
_vd:	.res 2
src:	.res 2
dst:	.res 2
line:	.res 1
t:	.res 1
_page:	.res 1		; 0 or 40: the hidden screen
_level:	.res 1
wave:	.res 1
	.segment "START"
	sei
	cld
	ldx #$ff
	txs
	lda #$66		; 2 MHz, inputs and outputs, picture on, stack in page 1, memory in place of the ROM
	sta $FFDF
	lda #0
	ldx #0
@z:	sta $00,x
	inx
	bne @z
	lda #>$0200		; memory that stays: 0200 to 1FFF, A000 to BFFF, D000 to EFFF
	ldx #$1E
	jsr clear
	lda #$A0
	ldx #$20
	jsr clear
	lda #$D0
	ldx #$20
	jsr clear
	lda #<__RAMCODE_LOAD__
	sta ptr1
	lda #>__RAMCODE_LOAD__
	sta ptr1+1
	lda #<__RAMCODE_RUN__
	sta ptr2
	lda #>__RAMCODE_RUN__
	sta ptr2+1
	ldx #>(__RAMCODE_SIZE__+255)
	ldy #0
@c:	lda (ptr1),y
	sta (ptr2),y
	iny
	bne @c
	inc ptr1+1
	inc ptr2+1
	dex
	bne @c
	lda #<$2000		; the stack of C
	sta sp
	lda #>$2000
	sta sp+1
	ldx #0			; tables for the copy: 8 points with the first in the highest bit become 7 with the first in the lowest
@t:	stx t
	ldy #8
@r:	lsr t
	rol
	dey
	bne @r
	sta t			; the byte turned round
	.repeat 7,k
	and #$7F
	sta H1+k*256,x
	.if k<6
	asl
	.endif
	.endrep
	lda t
	.repeat 7,k
	lsr
	sta L1+(6-k)*256,x
	.endrep
	inx
	bne @t
	ldx #0			; where the lines of the screen are
@l:	txa
	and #7
	asl
	asl
	sta t			; 400 each
	txa
	lsr
	lsr
	lsr
	lsr			; bit 3 is now in the carry: 80 each
	and #3
	ora t
	ora #$20
	sta _row_h,x
	lda #0
	ror
	sta t
	txa
	and #$C0		; 28 each 64 lines
	lsr
	lsr
	lsr
	sta src			; *8
	asl
	asl			; *32
	adc src
	ora t
	sta _row_l,x
	inx
	cpx #192
	bne @l
	jsr _draw_init
	jsr _setup
	lda #<irq
	sta $FFFE
	lda #>irq
	sta $FFFF
	lda #<none
	sta $FFFA
	lda #>none
	sta $FFFB
	lda #$7F		; interrupts from the first timer of each VIA only
	sta $FFDE
	sta $FFEE
	lda #$40
	sta $FFDB
	sta $FFEB
	lda #$3F		; the 6-bit output
	sta $FFE2
	lda #<17043		; the clock: 1022727 / 60
	sta $FFE4
	sta $FFE6
	lda #>17043
	sta $FFE5
	lda #$C0
	sta $FFEE
	cli
	jmp _main_
clear:	sta ptr1+1
	lda #0
	sta ptr1
	tay
@a:	sta (ptr1),y
	iny
	bne @a
	inc ptr1+1
	dex
	bne @a
	rts
	.segment "TABLES"
	.align 256
_H1:
H1:	.res 7*256
L1:	.res 7*256
_row_l:	.res 192
_row_h:	.res 192
	.segment "RAMCODE"
none:	rti
irq:	pha
	lda $FFDD
	and #$40
	beq @n
	lda $FFD4
	lda wave
	eor _level
	and _level
	sta wave
	sta $FFE0
@n:	lda $FFED
	and #$40
	bne @tick
	pla
	rti
@tick:	lda $FFE4
	txa
	pha
	tya
	pha
	lda BANK
	pha
	lda #1
	sta BANK
	cld
	cli			; the voice may come in between
	jsr ticking
	pla
	sta BANK
	pla
	tay
	pla
	tax
	pla
	rti
; a byte, a line of 40 or 32 bytes, to the pictures in bank 0
_vput:	ldy #0
	sty BANK
	sta (_vd),y
	iny
	sty BANK
	rts
_vmid:	ldy #0
	sty BANK
	ldy #31
	bne vl
_vline:	ldy #0
	sty BANK
	ldy #39
vl:
@a:	sta (_vd),y
	dey
	bpl @a
	ldy #1
	sty BANK
	rts
; 7 bytes of 8 points make 8 of 7
.macro	piece g
	.repeat 7,k
	ldy #g*7+k
	lda (src),y
	tax
	lda H1+k*256,x
	.if k>0
	ora t
	.endif
	ldy #g*8+k+4
	sta (dst),y
	lda L1+k*256,x
	.if k<6
	sta t
	.endif
	.endrep
	iny
	sta (dst),y
.endmacro
_copy_out: lda #0
	sta BANK
	lda #<_buf
	sta src
	lda #>_buf
	sta src+1
	lda #10
	sta line
@l:	tax
	lda _row_l,x
	sta dst
	lda _row_h,x
	ora _page
	sta dst+1
	piece 0
	piece 1
	piece 2
	piece 3
	lda src
	clc
	adc #STRIDE
	sta src
	bcc :+
	inc src+1
:	inc line
	lda line
	cmp #10+LINES
	beq :+
	jmp @l
:	lda #1
	sta BANK
	rts
