@ start.s : the first thing called: puts the program's own place into every word that holds an address (list at the end of the file), then goes on in C
	.section .text.entry,"ax"
	.arm
	.global start
start:	push	{r0-r5,lr}
	adr	r4,start
	ldr	r5,list
	add	r5,r5,r4
1:	ldr	r0,[r5]
	cmn	r0,#1
	beq	2f
	ldr	r1,[r4,r0]
	add	r1,r1,r4
	str	r1,[r4,r0]
	add	r5,r5,#4
	b	1b
2:	ldr	r5,list
	add	r5,r5,r4
	mvn	r0,#0
	str	r0,[r5]		@ the list is empty from now on
	pop	{r0-r5,lr}
	adr	r3,start
	ldr	r3,[r3,#-4]	@ the system leaves the place of its helpers before the program
	b	load
list:	.word	list_at-start
