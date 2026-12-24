@ start.S : the console calls the first address with its list of routines in r0
	.section .start,"ax"
	.arm
	.global _start
_start:	ldr r1,=functions
	str r0,[r1]
	ldr r1,=__bss_start
	ldr r2,=__bss_end
	mov r3,#0
1:	cmp r1,r2
	strlo r3,[r1],#4
	blo 1b
	bl start
2:	b 2b
	.ltorg
	.data
	.global functions
functions: .word 0
	.section .rodata
	.global datafile
	.balign 4
datafile: .incbin "data.bin"
