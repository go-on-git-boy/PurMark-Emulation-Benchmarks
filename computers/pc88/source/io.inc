; io.inc : talking to the second processor of the PC-88, that has the disc drives
send_cmd: ld c,a
	ld a,#0x0f		; attention
	out (0xff),a
1$:	in a,(0xfe)		; ready for it?
	bit 1,a
	jr z,1$
	ld a,#0x0e
	out (0xff),a
	jr put_it
send:	ld c,a
2$:	in a,(0xfe)
	bit 1,a
	jr z,2$
put_it:	ld a,c
	out (0xfd),a
	ld a,#9			; here it is
	out (0xff),a
3$:	in a,(0xfe)		; taken?
	bit 2,a
	jr z,3$
	ld a,#8
	out (0xff),a
4$:	in a,(0xfe)
	bit 2,a
	jr nz,4$
	ret
recv:	ld a,#0x0b		; ready
	out (0xff),a
1$:	in a,(0xfe)		; is there something?
	rrca
	jr nc,1$
	ld a,#0x0a
	out (0xff),a
	in a,(0xfc)
	ld c,a
	ld a,#0x0d		; taken
	out (0xff),a
2$:	in a,(0xfe)
	rrca
	jr c,2$
	ld a,#0x0c
	out (0xff),a
	ld a,c
	ret
; e sectors of track d from sector 1 on, to hl
track:	ld a,#2			; read
	call send_cmd
	ld a,e
	call send
	xor a
	call send
	ld a,d
	call send
	ld a,#1
	call send
	ld a,#6			; how did it go?
	call send_cmd
	call recv
	ld a,#3			; give it to me
	call send_cmd
	ld b,#0
1$:	call recv
	ld (hl),a
	inc hl
	djnz 1$
	dec e
	jr nz,1$
	ret
