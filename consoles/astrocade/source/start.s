; start of the cartridge: C3 as the first byte makes the console's own program jump here at once
	.globl _main,_line_irq,_frame_irq
	.area _HEADER (ABS)
	.org 0x2000
	jp go
	.org 0x2010
vec:	.dw _line_irq,_frame_irq
go:	di
	xor a
	out (0x0E),a
	ld sp,#0x5000
	ld hl,#0x4E10
	ld b,#0
clr:	ld (hl),#0
	inc hl
	djnz clr
	ld a,#0x20
	ld i,a
	im 2
	jp _main
	.area _CODE
	.area _B0
	.area _B1
	.area _B2
	.area _B3
	.area _MAZE
	.area _B4
	.area _DATA
