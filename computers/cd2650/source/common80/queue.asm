; queue.asm : letters on their way to a terminal wait in a queue of 1024. pump sends up to two of them; the clock of the computer calls it 500 times a second
; STATUS_, READY_ = port and bit that say that the next letter may go out, DATA_ = the port for it
	SECTION code_compiler
	PUBLIC _out_,outa,_ob
_out_:	ld a,(_ob)
	IFDEF NOQUEUE		; a computer without a clock: the letter goes out at once, the processor waits for the line
outa:	push af
q1:	in a,(STATUS_)
	and READY_
	jp z,q1
	pop af
	out (DATA_),a
	ret
	ELSE
	PUBLIC pump
	EXTERN head,tail,QUEUE_
; the letter in a into the queue. Keeps all other registers
outa:	push hl
	push de
	ld hl,(head)
	ld (hl),a
	inc hl
	ld a,h
	and 3
	or QUEUE_/256
	ld h,a
	ex de,hl
o1:	ld hl,(tail)		; full: wait
	ld a,l
	cp e
	jp nz,o2
	ld a,h
	cp d
	jp z,o1
o2:	ex de,hl
	di
	ld (head),hl
	ei
	pop de
	pop hl
	ret
pump:	ld b,2
	ld hl,(head)
	ex de,hl
	ld hl,(tail)
u1:	ld a,l
	cp e
	jp nz,u2
	ld a,h
	cp d
	ret z
u2:	in a,(STATUS_)
	and READY_
	ret z
	ld a,(hl)
	out (DATA_),a
	inc hl
	ld a,h
	and 3
	or QUEUE_/256
	ld h,a
	ld (tail),hl
	dec b
	jp nz,u1
	ret
	ENDIF
	SECTION bss_compiler
_ob:	defs 1
