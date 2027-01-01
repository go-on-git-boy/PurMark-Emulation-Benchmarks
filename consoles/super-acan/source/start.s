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
	jmp main
none:	rte
vblank:	movem.l %d0-%d7/%a0-%a6,-(%sp)
	move.w 0xF00000,%d0
	jsr vblank_c
	movem.l (%sp)+,%d0-%d7/%a0-%a6
	rte
	.globl __udivsi3	| the compiler's own division, for divisors of 16 bits, all that is needed here
__udivsi3: move.l %d2,-(%sp)
	move.l 8(%sp),%d0
	move.l 12(%sp),%d1
	moveq #0,%d2
	swap %d0
	move.w %d0,%d2
	divu %d1,%d2
	move.w %d2,%d0
	swap %d0
	move.w %d0,%d2
	divu %d1,%d2
	move.w %d2,%d0
	move.l (%sp)+,%d2
	rts
	.section .rodata.film,"a"
	.globl film
	.balign 2
film:	.incbin "film.bin"
