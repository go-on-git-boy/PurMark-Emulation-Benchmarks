! start.s : beginning of the cartridge, as in the console's own ones: the table of vectors at 80, the program at 480
	.section .text.start,"ax"
	.long vectors,0x0E3FFFFF,0,0xFFFFFFFF,0x02000000,0x02001FFF,0,0
	.ascii "PURMARK BENCHMARK, NOT MADE BY CASIO "
	.org 0x80
vectors:
	.long start,0x09080000,start,0x09080000
	.rept 7
	.long none
	.endr
	.long _picture_ends
	.rept 116
	.long none
	.endr
	.org 0x480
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
	.globl _film
	.balign 4
_film: .incbin "film.bin"
