; boot.s : a start program of our own for emulators, for those who don't own the console's. It shows the cartridge to the
; processor and jumps into our game; other games don't start with it
.setcpu "65C02"
.segment "CODE"
boot:	sei
	cld
	ldx #$ff
	txs
	ldx #15
:	lda way,x
	sta $200,x
	dex
	bpl :-
	jmp $200
way:	lda #1			; the cartridge's first 16 KB at 4000
	sta $32
	sta $33
	lda #$81		; and its second 32 KB at 8000
	sta $34
	stz $35
	jmp $4000
none:	rti
.segment "VECTORS"
.repeat 14
	.word none
.endrepeat
	.word boot,none
