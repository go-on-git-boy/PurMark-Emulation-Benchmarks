# the first lines of the program: Open Firmware starts it with the way back into itself in r5
	.section .start,"ax"
	.globl _start,firmware
_start:	lis 9,bss_from@ha
	la 9,bss_from@l(9)
	lis 10,bss_to@ha
	la 10,bss_to@l(10)
	li 0,0
1:	stw 0,0(9)
	addi 9,9,4
	cmplw 9,10
	blt 1b
	lis 9,entry@ha
	stw 5,entry@l(9)
	lis 1,stack_end@ha
	la 1,stack_end@l(1)
	addi 1,1,-64
	stw 0,0(1)
	bl main
1:	b 1b
# firmware(list): asks Open Firmware for something
firmware: lis 9,entry@ha
	lwz 9,entry@l(9)
	mtctr 9
	bctr
	.section .bss
	.balign 16
entry:	.space 16
	.space 65536
stack_end:
	.section .rodata
	.globl assets
	.balign 16
assets:	.incbin "assets.bin"
	.section .note.GNU-stack,"",@progbits
