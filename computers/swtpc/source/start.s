; start.s : beginning and clock, SWTPC 6800
	.setcpu 6800
	.export start
	.export _poll
	.export _tick
	.code
start:	sei
	lds #0x7fff
	ldx #0			; nothing in the memory of the game
s1:	clr 0,x
	inx
	cpx #0x100
	bne s1
	ldx #__bss
s2:	clr 0,x
	inx
	cpx #0x7f80
	bne s2
	ldaa #1
	staa @one+1
	ldaa #0x7e		; the helper routines jump through here
	ldx #tmp-1
	staa 0,x
	ldaa #>BITS
	staa @tptr
	ldaa #16
	staa @sub
	jsr queue		; where the letters wait
	ldx #beat		; the monitor program jumps to the address that stands in A000
	stx 0xa000
	ldaa #3			; the serial line: eight bits, one stop bit, an interrupt when it is free
	staa 0x8004
	ldaa #0x35
	staa 0x8004
	cli
	jsr _main_
; the line is free, 960 times a second: the next letter, or a sign that shows nothing. Sixteen of them make one tick
beat:	clra
	ldx @tail
	cpx @head
	beq b1
	ldaa 0,x
	inx
	stx @tail
	ldab @tail
	andb #3
	orab qpage+1
	stab @tail
b1:	staa 0x8005
	dec sub
	bne b2
	ldaa #16
	staa @sub
	ldx @_tick
	inx
	stx @_tick
b2:	rti
_poll:	rts
	.zp
_tick:	.word 0
sub:	.byte 0
