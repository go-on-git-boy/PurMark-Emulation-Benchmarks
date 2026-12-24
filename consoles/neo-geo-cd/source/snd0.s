	.area _CODE
	.globl _main,_cmd
	di
	ld sp,#0xfffc
	jp go
	.ds 0x38-7
	ei
	reti
	.ds 0x66-0x3b
	push af
	in a,(0)
	ld (_cmd),a
	out (0),a
	pop af
	retn
go:	ld hl,#0xf800
1$:	ld (hl),#0
	inc l
	jr nz,1$
	inc h
	ld a,h
	cp #0xff
	jr nz,1$
	jp _main
	.area _HOME
	.area _INITIALIZER
	.area _DATA
_cmd::	.ds 1
