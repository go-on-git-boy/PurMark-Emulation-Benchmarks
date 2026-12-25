; start.s : beginning, clock and the copy to the screen, JR-100
	.setcpu 6800
	.export start
	.export _poll
	.export _copy_out
	.export _tick
	.code
start:	sei
	lds #0x3fff
	ldx #0			; nothing in the memory of the game
s1:	clr 0,x
	inx
	cpx #0x100
	bne s1
	ldx #__bss
s2:	clr 0,x
	inx
	cpx #0x3f80
	bne s2
	ldaa #1
	staa @one+1
	ldaa #0x7e		; the helper routines jump through here
	ldx #tmp-1
	staa 0,x
	ldaa #>BITS
	staa @tptr
	ldaa #0x7f		; interface chip: no interrupts, timer 1 makes the tone, timer 2 counts on and on
	staa 0xc80e
	ldaa #0xa0
	staa 0xc802
	ldaa #0x20		; own signs on
	staa 0xc800
	clr 0xc80b
	ldaa #0xff
	staa 0xc808
	staa 0xc809
	bsr count
	stab @last+1
	staa @last
	jsr _main_
; timer 2 counts down with the clock of the processor, 894886 a second: to A, B
count:	ldaa 0xc809
	ldab 0xc808
	cmpa 0xc809
	bne count
	rts
; 14915 of them make a beat
_poll:	bsr count
	stab @now_+1
	staa @now_
	ldab @last+1
	ldaa @last
	subb @now_+1
	sbca @now_
	subb #<14915
	sbca #>14915
	bcs po1
	ldab @last+1
	ldaa @last
	subb #<14915
	sbca #>14915
	stab @last+1
	staa @last
	ldx @_tick
	inx
	stx @_tick
	bra _poll
po1:	rts
; 64 by 44 blocks, four of them in every sign
_copy_out: ldx #_buf
	stx @src
	ldx #0xc100
	stx @dst
	ldaa #22
	staa @n
c1:	ldab #8
	stab @k
	jsr _poll
c2:	ldx @src
	ldaa 0,x
	staa @up
	ldaa 8,x
	staa @down
	inx
	stx @src
	ldx @dst
	ldab #4
c3:	ldaa #0x08
	asl up
	rola
	asl up
	rola
	asl down
	rola
	asl down
	rola
	staa 0,x
	inx
	decb
	bne c3
	stx @dst
	dec k
	bne c2
	ldab @src+1
	addb #8
	stab @src+1
	bcc c4
	inc src
c4:	dec n
	bne c1
	rts
	.zp
_tick:	.word 0
last:	.word 0
now_:	.word 0
src:	.word 0
dst:	.word 0
n:	.byte 0
k:	.byte 0
up:	.byte 0
down:	.byte 0
