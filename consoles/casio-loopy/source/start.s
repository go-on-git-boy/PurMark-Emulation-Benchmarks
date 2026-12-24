! start.s : beginning of the cartridge. Our start file jumps to the address in the first word
	.section .text.start,"ax"
	.long start
	.ascii "CASIO LOOPY BENCHMARK, NOT MADE BY CASIO    "
	.balign 1024
vectors:
	.long start,0x09080000,start,0x09080000
	.rept 7
	.long none
	.endr
	.long _vblank
	.rept 116
	.long none
	.endr
start:	mov.l 1f,r15
	mov.l 2f,r0
	ldc r0,vbr
	mov.l 3f,r1
	mov.l 4f,r2
	mov #0,r0
5:	mov.l r0,@r1
	add #4,r1
	cmp/hs r2,r1
	bf 5b
	mov.l 6f,r0
	jmp @r0
	nop
none:	rte
	nop
	.balign 4
1:	.long 0x09080000
2:	.long vectors
3:	.long _bss
4:	.long _ebss
6:	.long _main
	.section .rodata
	.globl _datafile
	.balign 4
_datafile: .incbin "data.bin"
