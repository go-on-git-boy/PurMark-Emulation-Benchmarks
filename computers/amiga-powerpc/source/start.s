# the first lines of the program: started with addresses as they are (no translation), interrupts off
	.section .start,"ax"
	.globl _start
_start:	li 0,0			# no interrupts, addresses untranslated
	mtmsr 0
	isync
	lis 9,bss_from@ha
	la 9,bss_from@l(9)
	lis 10,bss_to@ha
	la 10,bss_to@l(10)
	li 0,0
1:	stw 0,0(9)
	addi 9,9,4
	cmplw 9,10
	blt 1b
	lis 1,stack_end@ha
	la 1,stack_end@l(1)
	addi 1,1,-64
	stw 0,0(1)
	bl main
1:	b 1b
	.section .bss
	.balign 16
	.space 65536
stack_end:
	.section .rodata
	.globl assets
	.balign 16
assets:	.incbin "assets.bin"
	.section .note.GNU-stack,"",@progbits
