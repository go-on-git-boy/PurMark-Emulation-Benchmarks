; start.s : beginning, clock, tone and the copy to the screen, Hitachi Basic Master Jr.
	.setcpu 6800
	.export start
	.export _poll
	.export _copy_out
	.export _tone
	.export _tick
	.export _half
	.code
start:	sei
	lds #0xaeff
	ldx #0			; nothing in the memory of the game
s1:	clr 0,x
	inx
	cpx #0x100
	bne s1
	ldx #__bss
s2:	clr 0,x
	inx
	cpx #0xae00
	bne s2
	ldaa #1
	staa @one+1
	ldaa #0x7e		; the helper routines jump through here
	ldx #tmp-1
	staa 0,x
	ldaa #>BITS
	staa @tptr
	ldaa #0x14		; memory instead of the monitor program, clock on
	staa 0xefd0
	ldx #beat
	stx 0xfff8
	ldx #none
	stx 0xfffa
	stx 0xfffc
	ldaa 0xee00		; the tape output is for sound
	ldaa #0x80		; a point for every bit, from 0900 on
	staa 0xefe0
	cli
	jsr _main_
; sixty times a second
beat:	ldaa 0xef00
	ldx @_tick
	inx
	stx @_tick
none:	rti
_poll:	rts
_tone:	ldaa #<10500		; about 14 ms
	staa @len+1
	ldaa #>10500
	staa @len
t1:	ldx @_half
t2:	dex
	bne t2
	ldaa @level
	eora #0x3e
	staa @level
	staa 0xee80
	ldab @len+1		; eight clocks a round
	ldaa @len
	subb @t8+1
	sbca @t8
	stab @len+1
	staa @len
	bcc t1
	rts
; 64 by 44 blocks of four by four points
_copy_out: ldab @_half+1		; for the tone: eight times the length of a half wave
	clra
	aslb
	rola
	aslb
	rola
	aslb
	rola
	stab @t8+1
	staa @t8
	ldx #_buf
	stx @src
	ldx #0x0900
	stx @dst
	ldaa #44
	staa @n
c1:	ldab #8
	stab @k
c2:	ldx @src
	ldab 0,x
	inx
	stx @src
	ldx @dst
	bsr four		; from the left, two blocks in every byte
	bsr four
	bsr four
	bsr four
	stx @dst
	dec k
	bne c2
	ldab @dst+1
	addb #96
	stab @dst+1
	bcc c4
	inc dst
c4:	dec n
	bne c1
	rts
four:	clra
	aslb
	bcc f1
	ldaa #0xf0
f1:	aslb
	bcc f2
	oraa #0x0f
f2:	staa 0,x
	staa 32,x
	staa 64,x
	staa 96,x
	inx
	rts
	.zp
_tick:	.word 0
_half:	.word 0
len:	.word 0
t8:	.word 0
src:	.word 0
dst:	.word 0
n:	.byte 0
k:	.byte 0
level:	.byte 0
