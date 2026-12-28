! span.s : the two loops that lay a picture along a line. r4 where, r5 how many (at least 1), r6 the picture, r7 u (16 bits behind the point);
! on the stack v times the picture's row length, du, dv likewise, the mask that keeps whole rows, the palette.
	.text
	.globl _span_solid,_span_holes
	.align 2
	.macro SETUP
	mov.l @(0,r15),r1
	mov.l @(4,r15),r2
	mov.l @(8,r15),r3
	mov.l r8,@-r15
	mov.l r9,@-r15
	mov.l r10,@-r15
	mov.l @(24,r15),r8
	mov.l @(28,r15),r9
	.endm
	.macro POINT		! r0: the color of the next point
	swap.w r1,r0
	and r8,r0
	mov r7,r10
	shlr16 r10
	add r10,r0
	add r2,r7
	mov.b @(r0,r6),r0
	add r3,r1
	mov.b @(r0,r9),r0
	.endm
_span_solid:
	SETUP
1:	POINT
	dt r5
	mov.b r0,@r4
	bf/s 1b
	add #1,r4
	mov.l @r15+,r10
	mov.l @r15+,r9
	rts
	mov.l @r15+,r8
	.align 2
_span_holes:
	SETUP
1:	POINT
	tst r0,r0
	bt 2f
	mov.b r0,@r4
2:	dt r5
	bf/s 1b
	add #1,r4
	mov.l @r15+,r10
	mov.l @r15+,r9
	rts
	mov.l @r15+,r8
