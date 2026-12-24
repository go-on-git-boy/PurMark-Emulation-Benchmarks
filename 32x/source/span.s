! span.s : the loops that put points on the screen. r4 to, r5 how many, r6 picture, r7 u, on the stack v, du, dv (16 bits behind the point, v times 64)
	.text
	.globl _span_whole,_span_holes
	.align 2
	.macro POINT	! r0: the next point of the picture
	swap.w r1,r0
	mov r7,r9
	and r8,r0
	shlr16 r9
	add r2,r7
	add r9,r0
	add r3,r1
	mov.b @(r0,r6),r0
	.endm
_span_whole:
	mov.l @(0,r15),r1
	mov.l @(4,r15),r2
	mov.l @(8,r15),r3
	mov.l r8,@-r15
	mov.l r9,@-r15
	mov r5,r0
	mov.w rowmask,r8
	and #3,r0
	mov.l r10,@-r15
	shlr2 r5
	tst r0,r0
	bt/s 2f
	mov r0,r10
1:	POINT
	dt r10
	mov.b r0,@r4
	bf/s 1b
	add #1,r4
2:	tst r5,r5
	bt 4f
	.align 2
3:	POINT
	mov.b r0,@r4
	POINT
	mov.b r0,@(1,r4)
	POINT
	mov.b r0,@(2,r4)
	POINT
	dt r5
	mov.b r0,@(3,r4)
	bf/s 3b
	add #4,r4
4:	mov.l @r15+,r10
	mov.l @r15+,r9
	rts
	mov.l @r15+,r8
	.align 2
_span_holes:
	mov.l @(0,r15),r1
	mov.l @(4,r15),r2
	mov.l @(8,r15),r3
	mov.l r8,@-r15
	mov.l r9,@-r15
	mov.w rowmask,r8
	shlr r5
	bf 6f
	POINT
	tst r0,r0
	bt 5f
	mov.b r0,@r4
5:	add #1,r4
6:	tst r5,r5
	bt 9f
	.align 2
7:	POINT
	tst r0,r0
	bt 8f
	mov.b r0,@r4
8:	POINT
	tst r0,r0
	bt 0f
	mov.b r0,@(1,r4)
0:	dt r5
	bf/s 7b
	add #2,r4
9:	mov.l @r15+,r9
	rts
	mov.l @r15+,r8
rowmask: .word 0x0FC0
