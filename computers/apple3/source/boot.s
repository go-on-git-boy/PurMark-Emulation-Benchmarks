; boot.s : block 0 of the disk. The computer's start program puts it to A000 and jumps to it. It reads tracks 1 to TRACKS into bank 1 from 2000 on and starts the game
	.include "tracks.inc"
DECODE = $0200
TWOS = $0300
dst = $10
want = $12
cnt = $13
field = $14
track = $18
pg = $19
	.org $A000
	sei
	cld
	lda #$FF
	sta $FFD3
	sta $FFD2
	ldx #$C6		; 1 MHz for the drive, inputs and outputs, picture off, stack in page 1, no ROM
	stx $FFDF
	tax
	txs
	lda #$0F
	sta $FFE3
	lda #1
	sta $FFEF		; bank 1
	lsr
	sta $FFD0		; page 0 at 0
	lda $C0EA		; the built-in drive
	lda $C0E9
	lda $C0EE
	lda $C0EC
	jsr tables
	lda #0
	sta track
	sta dst
	lda #$20
	sta dst+1
next:	inc track
	jsr step		; half a track, twice
	jsr step
	lda #0
	sta pg
@s:	lda pg			; pages 0 to 7 are in the sectors 0, 2, 4 .., pages 8 to 15 in 1, 3, 5 ..
	cmp #8
	rol
	and #15
	sta want
	jsr sector
	lda field+2
	cmp track
	bne again
	inc dst+1
	inc pg
	lda pg
	cmp #16
	bne @s
	lda track
	cmp #TRACKS
	bne next
	lda $C0E8
	jmp $2000
again:	lda track		; not on the right track: once more from the outside would need the computer's program; stop with a tone
	sta $C040
	jmp again
half:	.byte 0
step:	inc half
	lda half
	and #3
	asl
	tax
	lda $C0E1,x
	ldy #28			; about 35 thousandths of a second
	jsr wait
	lda $C0E0,x
	ldy #4
wait:	txa
	ldx #0
@a:	dex
	bne @a
	dey
	bne @a
	tax
	rts
	.include "read.inc"
	.assert *<=$A200, error, "block 0 is full"
