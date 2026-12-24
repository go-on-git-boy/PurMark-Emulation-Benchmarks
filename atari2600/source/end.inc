; the last bytes of every bank. x: the bank that goes on at F000
	.if *>$FFD0
	.error .sprintf("too long by %d",*-$FFD0)
	.endif
	.res $FFD0-*,$FF
goto:	lda $FFF6,x
	jmp $F000
boot:	sei
	cld
	ldx #$FF
	txs
	inx
	txa
@1:	sta 0,x
	inx
	bne @1
	beq goto
	.res $FFFA-*,$FF
	.word boot,boot,boot
