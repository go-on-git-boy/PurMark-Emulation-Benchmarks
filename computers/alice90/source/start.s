; start.s : beginning, clock, tone and the copy to the picture chip, Matra Alice 32 and 90
	.setcpu 6803
	.export start
	.export _poll
	.export _copy_out
	.export _tone
	.export _tick
	.export _half
	.export _mode
	.code
start:	sei
	lds #0x8fff
	ldx #0x80		; nothing in the memory of the game
s1:	clr 0,x
	inx
	cpx #0x100
	bne s1
	ldx #__bss
s2:	clr 0,x
	inx
	cpx #0x8f00
	bne s2
	ldaa #1
	staa @one+1
	ldaa #>BITS
	staa @tptr
	ldd 0x09
	std @last
	jsr _setup
	jsr _main_
; the processor counts its own clocks, 894886 a second. 14915 of them make a beat
_poll:	ldd 0x09
	subd @last
	subd #14915
	bcs po1
	ldd @last
	addd #14915
	std @last
	ldx @_tick
	inx
	stx @_tick
	bra _poll
po1:	rts
_tone:	ldd #12000		; about 14 ms
	std @len
t1:	ldx @_half
t2:	dex
	bne t2
	ldaa @_mode
	eora #0x80
	staa @_mode
	staa 0xbfff
	ldd @_half		; six clocks a round
	aslb
	rola
	addd @_half
	aslb
	rola
	std @t
	ldd @len
	subd @t
	std @len
	bcc t1
	rts
; 22 lines of 32 signs of our own. The chip puts each one into its memory by itself (command 31) and goes on to the next place
_copy_out: ldaa #0x31
	staa 0xbf20
	ldx #_buf
	ldaa #8
	staa @n
c1:	ldaa @n
	staa 0xbf26
	ldaa #4
	staa 0xbf27
	ldab #8
	stab @k
c2:	ldaa 0,x
	staa @r1
	ldaa 8,x
	staa @r2
	ldaa 16,x
	staa @r3
	ldab #4
c3:	ldaa #1		; a sign: 64 and three pairs of blocks
	asl r1
	rola
	asl r1
	rola
	asl r2
	rola
	asl r2
	rola
	asl r3
	rola
	asl r3
	rola
	staa 0xbf29	; register 1, and start the command
	decb
	bne c3
	inx
	dec k
	bne c2
	ldab #16
	abx
	pshx
	jsr _poll
	pulx
	inc n
	ldaa @n
	cmpa #30
	bne c1
	rts
	.zp
_tick:	.word 0
_half:	.word 0
_mode:	.byte 0
last:	.word 0
len:	.word 0
t:	.word 0
r1:	.byte 0
r2:	.byte 0
r3:	.byte 0
n:	.byte 0
k:	.byte 0
