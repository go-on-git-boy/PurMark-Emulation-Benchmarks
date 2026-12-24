@ bios.s : start programs of our own for an emulated DSi, written for this benchmark. They do only what the game needs: hand interrupts on and stop
@ the small processor until the next one (SWI 6). BIG=1 for the large processor, else the small one.
	.arm
	.section .text
	.global _start
_start:	b _start
	b _start
	b swi
	b _start
	b _start
	b _start
	b irq
	b _start
irq:	stmfd sp!,{r0-r3,r12,lr}
.if BIG
	mrc p15,0,r0,c9,c1,0		@ the word before the end of the fast data memory says where the game's part begins
	mov r0,r0,lsr #12
	mov r0,r0,lsl #12
	add r0,r0,#0x4000
.else
	mov r0,#0x4000000
.endif
	adr lr,1f
	ldr pc,[r0,#-4]
1:	ldmfd sp!,{r0-r3,r12,lr}
	subs pc,lr,#4
swi:
.if BIG
	movs pc,lr
.else
	stmfd sp!,{r0,r1}
	mov r0,#0x4000000
	mov r1,#0x80
	strb r1,[r0,#0x301]
	ldmfd sp!,{r0,r1}
	movs pc,lr
.endif
