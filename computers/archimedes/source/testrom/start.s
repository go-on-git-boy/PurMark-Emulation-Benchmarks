@ start.s : the test start file for MAME. Only what the game needs, all our own
	.text
	b reset
	b hang
	b swi_
	b hang
	b hang
	b hang
	b irq_
	b hang
hang:	b hang
reset:	ldr pc,=reset2
reset2:	ldr r0,=0x36E0004	@ pages of 8 KB, as in a computer with 1 MB
	str r0,[r0]
	mov r1,#0		@ the pages: number in the chips, place
	adr r2,pages
1:	ldmia r2!,{r1,r3,r4}
	cmp r4,#0
	beq 3f
2:	and r5,r1,#63		@ page bits 0-5 at 1, 6 at 0
	mov r5,r5,lsl #1
	tst r1,#64
	orrne r5,r5,#1
	mov r6,r3,lsr #13	@ place, bits 0-9 at 13, 10 and 11 at 10
	mov r7,r6,lsl #22
	orr r5,r5,r7,lsr #9
	mov r6,r6,lsr #10
	orr r5,r5,r6,lsl #10
	orr r5,r5,#0x3800000
	str r5,[r5]
	add r1,r1,#1
	add r3,r3,#0x2000
	subs r4,r4,#1
	bne 2b
	b 1b
3:	mov r0,#0		@ jump table at 0
	ldr r1,=0x3800000
	ldr r2,=0xEA000000+(0x3800000>>2)
	mov r3,#8
4:	ldr r4,[r1],#4
	add r4,r4,#0x3800000>>2
	bic r4,r4,#0xFF000000
	orr r4,r4,#0xEA000000
	str r4,[r0],#4
	subs r3,r3,#1
	bne 4b
	teqp pc,#0x0C000002	@ interrupt mode, no interrupts
	mov r0,r0
	ldr sp,=0x1C06000
	teqp pc,#0x0C000003	@ the mode of the calls
	mov r0,r0
	ldr sp,=0x1C08000
	bl setup
	teqp pc,#0x0C000003
	mov r0,r0
	mov r0,#0x8000		@ nothing there yet
	mov r1,#0
	str r1,[r0]
	b wait
	.org 0x100+0x200
wait:	mov r0,#0x8000		@ waits for the program (the test puts it there)
	ldr r1,[r0]
	cmp r1,#0
	beq wait
	teqp pc,#0		@ its own mode
	mov r0,r0
	mov pc,#0x8000
swi_:	stmfd sp!,{r0-r12,lr}
	bic r0,lr,#0xFC000003
	ldr r0,[r0,#-4]
	mov r1,sp
	teqp pc,#3		@ interrupts on
	mov r0,r0
	bl swi_c
	ldmfd sp!,{r0-r12,pc}^
irq_:	sub lr,lr,#4
	stmfd sp!,{r0-r12,lr}
	bl irq
	ldmfd sp!,{r0-r12,pc}^
	.globl umull_,smull_
pages:	.word 0,0x1FD8000,20		@ the screen
	.word 24,0x8000,76		@ the program
	.word 20,0x1C08000,1		@ sound
	.word 112,0x1C00000,4		@ stacks and values
	.word 127,0,1
	.word 0,0,0
	.ltorg
