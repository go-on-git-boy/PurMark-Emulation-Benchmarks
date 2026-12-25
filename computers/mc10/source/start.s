; start.s : beginning, clock, tone and the copy to the screen, TRS-80 MC-10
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
; 64 by 44 blocks of two by two points, 16 bytes a line
_copy_out: ldx #_buf
	stx @src
	ldx #0x4000
	stx @dst
	ldaa #44
	staa @n
c1:	ldab #8
	stab @k
c2:	ldx @src
	ldab 0,x
	inx
	stx @src
	pshb
	lsrb
	lsrb
	lsrb
	lsrb
	ldx #WIDE
	abx
	ldaa 0,x
	pulb
	andb #15
	ldx #WIDE
	abx
	ldab 0,x
	ldx @dst
	std 0,x
	std 16,x
	inx
	inx
	stx @dst
	dec k
	bne c2
	ldab #16
	abx
	stx @dst
	jsr _poll
	dec n
	bne c1
	rts
WIDE:	.byte 0,3,12,15,48,51,60,63,192,195,204,207,240,243,252,255
	.zp
_tick:	.word 0
_half:	.word 0
_mode:	.byte 0
last:	.word 0
len:	.word 0
t:	.word 0
src:	.word 0
dst:	.word 0
n:	.byte 0
k:	.byte 0
