@ start.s : an absolute program, loaded at 8000 by RISC OS
	.section .start,"ax"
	swi 0x10		@ OS_GetEnv: r1 is the end of our memory
	mov sp,r1
	ldr r0,=_bss_start
	ldr r1,=_bss_end
	mov r2,#0
1:	cmp r0,r1
	strcc r2,[r0],#4
	bcc 1b
	bl c_main
2:	b 2b
	.text
	.globl swi,__aeabi_idiv,__aeabi_uidiv,__aeabi_idivmod,__aeabi_uidivmod
@ swi(number, registers) : the call is put together in memory (no cache on an ARM2, and an ARM3 has the word made once for each number: see table)
swi:	stmfd sp!,{r4,r5,r11,lr}
	mov r11,r1
	adr r4,table
1:	ldr r5,[r4],#8
	cmp r5,r0
	bne 1b
	sub r4,r4,#4
	ldmia r11,{r0-r3}
	mov lr,pc
	mov pc,r4		@ comes back behind this
	stmia r11,{r0-r3}
	ldmfd sp!,{r4,r5,r11,pc}
	.macro call n
	.word \n
	b do_\n
	.endm
	.macro does n
do_\n:	swi \n+0x20000		@ the X form: errors do nothing
	mov pc,lr
	.endm
table:	call 0x00
	call 0x06
	call 0x2A
	call 0x31
	call 0x36
	call 0x42
	call 0x40140
	call 0x40185
	call 0x40189
	does 0x00
	does 0x06
	does 0x2A
	does 0x31
	does 0x36
	does 0x42
	does 0x40140
	does 0x40185
	does 0x40189
@ divisions: r0/r1, the rest in r1
__aeabi_idiv:
__aeabi_idivmod:
	stmfd sp!,{r4,r5,lr}
	eor r4,r0,r1
	mov r5,r0
	cmp r0,#0
	rsbmi r0,r0,#0
	cmp r1,#0
	rsbmi r1,r1,#0
	bl __aeabi_uidivmod
	cmp r4,#0
	rsbmi r0,r0,#0
	cmp r5,#0
	rsbmi r1,r1,#0
	ldmfd sp!,{r4,r5,pc}
__aeabi_uidiv:
__aeabi_uidivmod:
	mov r2,r0
	mov r0,#0
	mov r3,#1
	cmp r1,#0
	moveq pc,lr
1:	cmp r1,#0x80000000
	cmpcc r1,r2
	movcc r1,r1,lsl #1
	movcc r3,r3,lsl #1
	bcc 1b
2:	cmp r2,r1
	subcs r2,r2,r1
	orrcs r0,r0,r3
	movs r3,r3,lsr #1
	movne r1,r1,lsr #1
	bne 2b
	mov r1,r2
	mov pc,lr
@ two words on the stack become the low and high half of their product; back by ip, which holds the flags too
	.globl umull_,smull_
smull_:	stmfd sp!,{r0-r4}
	ldr r0,[sp,#20]
	ldr r1,[sp,#24]
	stmfd sp!,{ip}
	stmfd sp!,{r0}
	stmfd sp!,{r1}
	mov ip,pc
	b umull_
	ldmfd sp!,{r2}		@ low
	ldmfd sp!,{r3}		@ high
	ldmfd sp!,{ip}
	cmp r0,#0
	submi r3,r3,r1
	cmp r1,#0
	submi r3,r3,r0
	str r2,[sp,#20]
	str r3,[sp,#24]
	ldmfd sp!,{r0-r4}
	movs pc,ip
umull_:	stmfd sp!,{r0-r6}
	ldr r0,[sp,#28]
	ldr r1,[sp,#32]
	mov r2,r0,lsr #16
	mov r3,r1,lsr #16
	bic r0,r0,r2,lsl #16
	bic r1,r1,r3,lsl #16
	mul r4,r0,r1		@ low by low
	mul r5,r2,r1
	mul r6,r0,r3
	mul r0,r2,r3
	adds r5,r5,r6
	addcs r0,r0,#0x10000
	adds r4,r4,r5,lsl #16
	adc r0,r0,r5,lsr #16
	str r4,[sp,#28]
	str r0,[sp,#32]
	ldmfd sp!,{r0-r6}
	movs pc,ip
	.ltorg
