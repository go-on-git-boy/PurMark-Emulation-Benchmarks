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
#ifdef TIME
3:	.long 0x97FC
#else
3:	.long 0xB7FC
#endif
	.endm
	ISR vbin,_blank_in
	ISR vbout,_blank_out
	ISR dmaend,_dma_end
#ifdef TIME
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
#ifdef TIME
	.long drawend
#else
	.long other
#endif
	.rept 50
	.long other
	.endr

! points(const V3* p,int n,u32* xy,const s16* w) : n points of a thing to places on the screen. w: three rows of four numbers for far, across and down, then h, the middle across << 16, the middle down.
! xy gets across << 16 | down, 128 places behind it far * 4096. The divider works while the next rows are multiplied
	.text
	.align 4
	.globl _points
_points: mov.l r8,@-r15
	mov.l r9,@-r15
	mov.l r10,@-r15
	mov.l r11,@-r15
	mov.l r12,@-r15
	mov.l r13,@-r15
	mov.l @(24,r7),r10
	mov.l @(28,r7),r11
	mov r7,r0
	add #32,r0
	mov.l @r0,r12
	mov #-1,r9
	shll8 r9
	mov.l nearest,r8
	mov #2,r13
	shll8 r13
	add r6,r13
	bra 2f
	nop
	.align 4
nearest: .long 110*4096
	.align 4
2:	clrmac
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	add #-8,r4
	sts macl,r0
	cmp/gt r8,r0
	bt 1f
	mov r8,r0
1:	mov.l r0,@r9
	clrmac
	mov.l r0,@r13
	mov #0,r0
	mov.l r10,@(16,r9)
	add #4,r13
	mov.l r0,@(20,r9)
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	add #-8,r4
	sts macl,r1
	clrmac
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	mac.w @r7+,@r4+
	add #-24,r7
	sts macl,r2
	mov.l @(20,r9),r3
	dmuls.l r1,r3
	sts mach,r1
	dmuls.l r2,r3
	shll16 r1
	add r11,r1
	sts mach,r2
	add r12,r2
	extu.w r2,r2
	or r2,r1
	dt r5
	mov.l r1,@r6
	bf/s 2b
	add #4,r6
	mov.l @r15+,r13
	mov.l @r15+,r12
	mov.l @r15+,r11
	mov.l @r15+,r10
	mov.l @r15+,r9
	rts
	mov.l @r15+,r8

! u32* faces_in(const Face* f,int n,u32* c,u32 at,u16* head,int tail) : the faces of a thing that lies in the picture as a whole: those that look at the eye become orders in the list for the picture chip.
! c: where the next order goes, at: its place in the picture memory / 8, head: the first order of every depth, tail: from there to the last ones. faces_cut also leaves out what lies outside. Both give back the new c
	.macro FACES name,cutting
	.align 4
	.globl _\name
_\name: mov.l r8,@-r15
	mov.l r9,@-r15
	mov.l r10,@-r15
	mov.l r11,@-r15
	mov.l r12,@-r15
	mov.l r13,@-r15
	mov.l r14,@-r15
	mov.l @(28,r15),r8
	mov #-64,r9
	shll16 r9
	shll8 r9		! the fast memory: places on the screen, 512 further on how far
	bra 1f
	nop
	.align 4
1:	mov.b @r4+,r0
	mov.b @r4+,r2
	extu.b r0,r0
	mov.b @r4+,r3
	shll2 r0
	mov.l @(r0,r9),r10
	mov r0,r1
	extu.b r2,r0
	shll2 r0
	mov.l @(r0,r9),r11
	mov r0,r2
	extu.b r3,r0
	shll2 r0
	mov.l @(r0,r9),r12
	mov r0,r3
	swap.w r10,r13
	swap.w r11,r0
	sub r13,r0
	mov r12,r14
	sub r10,r14
	muls.w r14,r0
	swap.w r12,r14
	sub r13,r14
	mov r11,r13
	sub r10,r13
	sts macl,r0
	muls.w r13,r14
	sts macl,r14
	cmp/gt r14,r0
	bf 8f
	mov.b @r4+,r0
	mov #2,r14
	extu.b r0,r0
	shll8 r14
	shll2 r0
	add r9,r14
	mov.l @(r0,r9),r13
	mov.l @(r0,r14),r0
	add r14,r1
	add r14,r2
	mov.l @r1,r1
	add r14,r3
	mov.l @r2,r2
	add r0,r1
	mov.l @r3,r3
	add r2,r1
	add r3,r1
	.if \cutting
	mov.l 6f,r14
	mov r14,r0
	sub r10,r0
	mov r14,r2
	sub r11,r2
	and r2,r0
	mov r14,r2
	sub r12,r2
	and r2,r0
	sub r13,r14
	and r14,r0
	mov r10,r2
	and r11,r2
	and r12,r2
	and r13,r2
	mov.l 7f,r14
	or r2,r0
	tst r14,r0
	bf 9f
	.endif
	shlr16 r1
	shlr r1
	shll2 r1
	add r8,r1
	mov.w @r1,r2
	mov.w r7,@r1
	extu.w r2,r2
	tst r2,r2
	bf 2f
	mov.l @(32,r15),r0
	mov.w r7,@(r0,r1)
2:	mov.l @r4+,r0
	mov.l r10,@(12,r6)
	mov.l @r4+,r1
	mov.l r11,@(16,r6)
	mov.l @r4+,r3
	mov.l r12,@(20,r6)
	mov.l r13,@(24,r6)
	mov.l r3,@(28,r6)
	shll16 r3
	mov.l r0,@(4,r6)
	or r2,r3
	mov.l r1,@(8,r6)
	add #4,r7
	mov.l r3,@r6
	dt r5
	bf/s 1b
	add #32,r6
	bra 5f
	nop
8:	add #13,r4
	dt r5
	bf 1b
	bra 5f
	nop
	.if \cutting
9:	add #12,r4
	dt r5
	bf 1b
	.endif
5:	mov.l @r15+,r14
	mov.l @r15+,r13
	mov.l @r15+,r12
	mov.l @r15+,r11
	mov.l @r15+,r10
	mov.l @r15+,r9
	mov.l @r15+,r8
	rts
	mov r6,r0
	.align 4
	.if \cutting
6:	.long 0x013F00DF
7:	.long 0x80008000
	.endif
	.endm
	FACES faces_in,0
	FACES faces_cut,1
