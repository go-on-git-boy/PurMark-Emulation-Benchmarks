/* start.S : the start (own work): the last word of the ROM jumps here; copies the program to the memory */
	.section .boot,"ax"
	.globl _start
_start:	lis 4,_load@h
	ori 4,4,_load@l
	lis 5,_text@h
	ori 5,5,_text@l
	lis 6,_edata@h
	ori 6,6,_edata@l
1:	lwz 0,0(4)
	stw 0,0(5)
	addi 4,4,4
	addi 5,5,4
	cmplw 5,6
	blt 1b
	lis 6,_end@h
	ori 6,6,_end@l
	li 0,0
2:	stw 0,0(5)
	addi 5,5,4
	cmplw 5,6
	blt 2b
	lis 1,0x003F
	stwu 0,-32(1)
	li 13,0
	lis 3,board_main@h
	ori 3,3,board_main@l
	mtctr 3
	bctr
	.section .last,"ax"
	b _start
