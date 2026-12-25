; l_results.s : the sums of the last page: writes the check number and whether it is the right one
	.include "com.inc"
	.include "fixed.sym"
	.include "v_results.inc"
	.org $F000
	jmp init
	jmp f1
	jmp f2
	rts		; nothing to prepare
init:	lda phase	; the silent part at the end goes round and round, the page stays
	cmp #6
	beq @1
	ldx #own
@2:	T
	W
	lda #0
	.repeat 8
	sta 0,x
	inx
	.endrepeat
	cpx #own+64
	bcc @2
@1:	rts
f1:	lda phase
	cmp #6
	beq @9
	lda step+1
	bne @9
	ldx step	; it is 1 the first time
	dex
	txa
	cmp #8
	bcc digit
	cmp #13
	bcs @9
	jmp right
@9:	rts
; one digit in every picture: digit t0
digit:	sta t0
	T
	W
	lda t0
	lsr
	eor #3
	tax
	lda ch,x	; high byte of the high half first
	sta t1
	lda t0
	lsr
	bcs @1
	lsr t1
	lsr t1
	lsr t1
	lsr t1
@1:	T
	W
	lda t1
	and #15
	sta t1
	asl
	asl
	adc t1
	sta t1		; 5 bytes for each digit
	lda t0
	clc
	adc #1
	lsr
	tax
	lda col,x	; which table in the memory
	tax
	T
	W
	ldy t1
	lda t0
	lsr
	bcc low
	.repeat 5,I
	.if I>0
	T
	W
	ldy t1
	.endif
	lda hexd+I,y
	asl
	asl
	asl
	asl
	ora 6+I,x
	sta 6+I,x
	.endrepeat
	T
	W
	rts
low:	.repeat 5,I
	.if I=3
	T
	W
	ldy t1
	.endif
	lda hexd+I,y
	ora 6+I,x
	sta 6+I,x
	.endrepeat
	T
	W
	rts
; RIGHT or WRONG, a fifth of it in every picture
right:	sbc #7		; carry is clear: minus 8
	sta t0
	T
	W
	lda ch
	cmp #<(EXPECT)
	bne wr
	lda ch+1
	cmp #>(EXPECT)
	bne wr
	lda ck
	cmp #<(EXPECT>>16)
	bne wr
	lda ck+1
	cmp #>(EXPECT>>16)
	bne wr
	lda #$B8
	ldy #0
	beq vdc
wr:	lda #$46
	ldy #25
vdc:	sta okc
	sty t1
	T
	W
	lda t0
	asl
	asl
	adc t0
	adc t1
	tay
	ldx t0
	lda col,x
	tax
	.repeat 5,I
	.if I=3
	sty t2
	T
	W
	ldy t2
	.endif
	lda verdict+I,y
	sta I,x
	.endrepeat
	rts
f2:	rts
col:	.byte rm0,rm1,rm2,rm3,rm4
	.include "results_x.inc"
