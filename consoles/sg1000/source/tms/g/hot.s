; hot.s : SG-1000 start, interrupt (counts pictures) and the fast loading
	.module hot
	.globl _main,_tick,_loads,_names,_nload,_strm,_bank,_va,_vset
	.globl s__INITIALIZER,s__INITIALIZED,l__INITIALIZER
	.area _HEADER (ABS)
	.org 0x0000
	di
	im 1
	ld sp,#0xC3F8		; the last bytes of the 1 K stay free: the bank switch lies over them
	jp go
	.org 0x0038
	push af
	in a,(0xBF)
	push hl
	ld hl,(_tick)
	inc hl
	ld (_tick),hl
	pop hl
	pop af
	ei
	ret
	.org 0x0066		; the pause button: nothing
	retn
	.org 0x0080
go:	ld hl,#0xC000
	ld de,#0xC001
	ld bc,#0x03F6
	ld (hl),#0
	ldir
	xor a,a			; the usual order of the banks, no memory on the cartridge
	ld (0xFFFC),a
	ld (0xFFFD),a
	inc a
	ld (0xFFFE),a
	ld bc,#l__INITIALIZER
	ld a,b
	or a,c
	jr z,1$
	ld de,#s__INITIALIZED
	ld hl,#s__INITIALIZER
	ldir
1$:	ld hl,#regs
	ld bc,#0x10BF
	otir
	in a,(0xBF)
	ei
	call _main
2$:	jr 2$
; mode 2, screen off, names 1800, colours 2000, signs 0000, figures 1B00 and 3800, edge black
regs:	.db 0x02,0x80,0x82,0x81,0x06,0x82,0xFF,0x83,0x03,0x84,0x36,0x85,0x07,0x86,0x01,0x87
	.area _CODE
	.area _HOME
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
_tick::	.ds 2
_strm::	.ds 2
_bank::	.ds 1
_nload:: .ds 1
_va::	.ds 2
	.area _INITIALIZED
	.area _BSS
	.area _HEAP
	.area _CODE
; de: place in the picture memory with 4000 added. The interrupt reads the chip and so forgets a half sent place: send it again
setde:	ld a,(_tick)
	ld c,a
	ld a,e
	out (0xBF),a
	ld a,d
	out (0xBF),a
	ld a,(_tick)
	cp a,c
	ret z
	in a,(0xBF)		; the interrupt came in between: forget the half
	jr setde
_vset::	ld de,(_va)
	jp setde
; switches to the bank in a (hl stays)
bankto:	inc a			; bank 0 is the program
	ld (0xFFFF),a
	ret
; hl near the end of a bank: the next one
edge:	ld a,h
	cp a,#0xBF
	ret c
	ld a,l
	cp a,#0x80
	ret c
	ld a,(_bank)
	inc a
	ld (_bank),a
	call bankto
	ld hl,#0x8000
	ret
; _nload signs from the stream
_loads:: ld a,(_bank)
	call bankto
	ld hl,(_strm)
	ld a,(_nload)
	or a,a
	ret z
	ld b,a
1$:	push bc
	ld a,h
	cp a,#0xBF
	call nc,edge
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	bit 7,d
	jr z,2$
	res 7,d
	ld b,(hl)		; a sign that came before: its bank and place
	inc hl
	ld c,(hl)
	inc hl
	ld a,(hl)
	inc hl
	push hl
	ld h,a
	ld l,c
	ld a,b
	call bankto
	call sign
	ld a,(_bank)
	call bankto
	pop hl
	jr 3$
2$:	call sign
3$:	pop bc
	djnz 1$
	ld (_strm),hl
	ret
; one sign at hl to de: a byte that says which lines bring a new colour (top bit: all points off), 8 lines of points, colours
redo:	in a,(0xBF)
	jp setde
sign:
	ld a,(_tick)
	ld c,a
	ld a,e
	out (0xBF),a
	ld a,d
	out (0xBF),a
	ld a,(_tick)
	cp a,c
	call nz,redo
	ld c,#0xBE
	ld a,(hl)
	inc hl
	or a,a
	jp p,2$
	ex af,af'
	ld b,#8
	xor a,a
1$:	out (0xBE),a
	nop
	nop
	djnz 1$
	jr 3$
2$:	ex af,af'
	.rept 8
	outi
	nop
	nop
	.endm
3$:	set 5,d
	ld a,(_tick)
	ld c,a
	ld a,e
	out (0xBF),a
	ld a,d
	out (0xBF),a
	ld a,(_tick)
	cp a,c
	call nz,redo
	ld c,#0xBE
	ex af,af'
	add a,a
	ld d,a
	ld e,(hl)
	inc hl
	out (c),e
	.rept 7
	sla d
	jr nc,.+4
	ld e,(hl)
	inc hl
	nop
	out (c),e
	.endm
	ret
; rows of the name table, until a length of 0
_names:: ld a,(_bank)
	call bankto
	ld hl,(_strm)
1$:	call edge
	ld a,(hl)
	inc hl
	or a,a
	jr z,3$
	ld b,a
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	call setde
	ld c,#0xBE
2$:	outi
	nop
	nop
	jp nz,2$
	jr 1$
3$:	ld (_strm),hl
	ret
