@ start.s : the first words of the game. The console loads the file anywhere in memory and jumps to its first word;
@ here the game corrects the addresses inside itself (list at the end of the file, written by pack.py) and goes on in C.
	.arch armv6
	.arm
	.section .start,"ax"
	.global _start, turn, cofirst
_start:	push	{r0-r2,lr}
	adr	r3, _start		@ where the game lies
	ldr	r0, fixlist		@ filled in by pack.py: place of the list, 0 when done
	cmp	r0, #0
	beq	2f
	add	r0, r0, r3
1:	ldr	r1, [r0], #4
	cmn	r1, #1
	ldrne	r2, [r1, r3]
	addne	r2, r2, r3
	strne	r2, [r1, r3]
	bne	1b
	mov	r0, #0
	str	r0, fixlist
2:	ldr	r1, [r3, #-4]		@ the console's own functions, for a loader that hands over no list
	pop	{r0,r2,r3,lr}
	cmp	r2, #0
	movne	r1, r2
	mov	r2, r3
	b	load
	.global	fixlist
fixlist: .word	0x12345678
@ turn(int** from, int* to): goes on with the other one of the two courses of work
turn:	push	{r4-r11,lr}
	str	sp, [r0]
	mov	sp, r1
	pop	{r4-r11,pc}
cofirst: bl	work
	b	.
