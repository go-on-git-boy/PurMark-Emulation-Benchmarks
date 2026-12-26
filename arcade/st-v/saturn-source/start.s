! start.s : where both processors begin, and the four interrupts the game uses
	.section .head,"ax"
	.globl _start,_vectors,_slave_start
_start:	mov.l 1f,r0
	ldc r0,sr
	mov.l 2f,r15
	mov.l 3f,r0
	ldc r0,vbr
	mov.l 4f,r1
	mov.l 5f,r2
	mov #0,r0
6:	mov.l r0,@r1
	add #4,r1
	cmp/hs r2,r1
	bf 6b
	mov.l 7f,r0
	jmp @r0
	nop
_slave_start: mov.l 1f,r0
	ldc r0,sr
	mov.l 8f,r15
	mov.l 3f,r0
	ldc r0,vbr
	mov.l 9f,r0
	jmp @r0
	nop
	.align 2
1:	.long 0xF0
2:	.long 0x060FF000
3:	.long _vectors
4:	.long __bss
5:	.long __end
7:	.long _main
8:	.long 0x060FFF00
9:	.long _slave
	.macro ISR name,to
\name:	mov.l r0,@-r15
	mov.l r1,@-r15
	mov.l r2,@-r15
	mov.l r3,@-r15
	mov.l r4,@-r15
	mov.l r5,@-r15
	mov.l r6,@-r15
	mov.l r7,@-r15
	sts.l pr,@-r15
	sts.l mach,@-r15
	sts.l macl,@-r15
	mov.l 1f,r0
	jsr @r0
	nop
	mov.l 2f,r1		! taking an interrupt closes the door for all others: open it again
	mov.l 3f,r0
	mov.l r0,@r1
	lds.l @r15+,macl
	lds.l @r15+,mach
	lds.l @r15+,pr
	mov.l @r15+,r7
	mov.l @r15+,r6
	mov.l @r15+,r5
	mov.l @r15+,r4
	mov.l @r15+,r3
	mov.l @r15+,r2
	mov.l @r15+,r1
	mov.l @r15+,r0
	rte
	nop
	.align 2
1:	.long \to
2:	.long 0x25FE00A0
#ifdef STV
3:	.long 0x97FC
#else
3:	.long 0xB7FC
#endif
	.endm
	ISR vbin,_blank_in
	ISR vbout,_blank_out
	ISR dmaend,_dma_end
#ifdef STV
	ISR drawend,_draw_end
#endif
other:	rte
	nop
	.align 4
_vectors: .rept 64
	.long other
	.endr
	.long vbin
	.long vbout
	.rept 9
	.long other
	.endr
	.long dmaend
	.long other
#ifdef STV
	.long drawend
#else
	.long other
#endif
	.rept 50
	.long other
	.endr
