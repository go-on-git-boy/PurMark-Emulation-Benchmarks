; sub12.s : the small processor of System 23, own work: puts what the game leaves in the shared memory into the sound chip. Pairs of register and value in a ring, the game says how far it has written
	.h8300h
	.text
	.long start
	.org 0x400
start:	ldc #0xC0,ccr
	mov.l #0x08FFF0,er7
	mov.l #0x080100,er0
	sub.w r1,r1
	mov.w r1,@0x080002:24
loop:	mov.w @0x080000:24,r2
	cmp.w r2,r1
	beq loop
	sub.l er3,er3
	mov.w r1,r3
	add.l er0,er3
	mov.w @er3,r4
	mov.w @(2,er3),r5
	sub.l er6,er6
	mov.w r4,r6
	add.l #0x280000,er6
	mov.w r5,@er6
	add.w #4,r1
	and.w #0x0fff,r1
	bra loop
