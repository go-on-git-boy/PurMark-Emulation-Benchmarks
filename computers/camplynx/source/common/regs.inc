; regs.inc : the interrupt keeps every register
	.macro keepall
	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ex af,af'
	push af
	.endm
	.macro backall
	pop af
	ex af,af'
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	.endm
	.macro areas
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
	.area _CODE
	.endm
