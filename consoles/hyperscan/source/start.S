# start.S : where the program begins, and the pictures
	.section .vectors,"ax"
	.space 4
	.section .start,"ax"
	.global _start
_start:	la r0,stack_top
	la r28,_gp
	la r8,__bss_start
	la r9,__bss_end
	ldi r10,0
1:	sw r10,[r8]+,4
	cmp.c r8,r9
	bne 1b
	jl start
2:	j 2b
	.section .rodata
	.global datafile
	.align 2
datafile: .incbin "data.bin"
