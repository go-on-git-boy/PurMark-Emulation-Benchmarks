; boot.s : block 0 of the disc, loaded to 0800 and started with 16 times the slot in X. Reads the rest with the disc's own driver
	.org $0800
	.byte 1
	stx $43
	txa
	lsr
	lsr
	lsr
	lsr
	ora #$C0
	sta $49
	sta drv+2
	lda #0
	sta $48
	ldy #$FF
	lda ($48),y
	sta drv+1
	lda #1
	sta $42
	sta $46
	lda #0
	sta $44
	sta $47
	lda #$0C
	sta $45
next:	
drv:	jsr $C500
	bcs err
	inc $45
	inc $45
	inc $46
	dec count
	bne next
	jmp $0C00
err:	jmp err
count:	.byte 0
