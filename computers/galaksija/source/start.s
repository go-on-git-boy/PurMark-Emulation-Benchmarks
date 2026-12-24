; start.s : beginning, interrupt and the copy to the screen, Galaksija
	.module start
	.globl s__DATA,_main_,_tick,_buf,_show,_now
	.area _HEADER (ABS)
	.org 0x2a00
	.dw irq
go:	ld sp,#0x4000
	ld hl,#s__DATA
	ld de,#s__DATA+1
	ld bc,#0x3f80
	push hl
	ld h,b
	ld l,c
	pop bc
	or a
	sbc hl,bc
	ld b,h
	ld c,l
	ld hl,#s__DATA
	ld (hl),#0
	ldir
	ei
	jp _main_
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
_tick:	.ds 2
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
irq:	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
	ei
	reti
_now:	ld hl,(_tick)		; no di: the emulator shows nothing while interrupts are off
	ld de,(_tick)
	or a
	sbc hl,de
	jr nz,_now
	ret
; three lines of blocks make a line of signs
_show:	push ix
	ld ix,#_buf
	ld hl,#0x2800
	ld b,#15
1$:	push bc
	ld b,#8
2$:	push bc
	ld c,0(ix)
	ld d,8(ix)
	ld e,16(ix)
	inc ix
	ld b,#4
3$:	xor a			; the lowest dots first: 32 is below on the right
	rlc e
	jr nc,4$
	set 4,a
4$:	rlc e
	jr nc,5$
	set 5,a
5$:	rlc d
	jr nc,6$
	set 2,a
6$:	rlc d
	jr nc,7$
	set 3,a
7$:	rlc c
	jr nc,8$
	set 0,a
8$:	rlc c
	jr nc,9$
	set 1,a
9$:	or #0x80
	ld (hl),a
	inc hl
	djnz 3$
	pop bc
	djnz 2$
	ld de,#16
	add ix,de
	pop bc
	djnz 1$
	pop ix
	ret
