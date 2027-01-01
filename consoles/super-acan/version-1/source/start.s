| start.s : beginning of the cartridge
	.section .text.start,"ax"
	.long 0xFCFFF0,start
	.rept 29
	.long none
	.endr
	.long vblank
	.rept 32
	.long none
	.endr
	.ascii "SUPER A'CAN BENCHMARK, NOT MADE BY FUNTECH      "
start:	move.w #0x2700,%sr
	lea 0xFCFFF0,%sp
	lea _bss,%a0
	lea _ebss,%a1
1:	clr.w (%a0)+
	cmp.l %a0,%a1
	bhi 1b
	jmp cmain
none:	rte
vblank:	movem.l %d0-%d7/%a0-%a6,-(%sp)
	move.w 0xF00000,%d0
	jsr vblank_c
	movem.l (%sp)+,%d0-%d7/%a0-%a6
	rte
	.section .rodata
	.globl datafile
	.balign 2
datafile: .incbin "data.bin"
