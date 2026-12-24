@ start9.s : first steps of the large processor: memory regions, cache, fast memory, stacks, then main
	.arm
	.section .start,"ax"
	.global _start
_start:	mov r0,#0x4000000
	str r0,[r0,#0x208]
	msr cpsr_c,#0xDF
	ldr r1,=0x2078			@ everything off
	mcr p15,0,r1,c1,c0,0
	mov r1,#0
	mcr p15,0,r1,c7,c5,0
	mcr p15,0,r1,c7,c6,0
	mcr p15,0,r1,c7,c10,4
	ldr r1,=0x0B00000A		@ fast data memory: 16 KB at 0B000000
	mcr p15,0,r1,c9,c1,0
	mov r1,#0x20			@ fast code memory: from 0, repeated to 02000000
	mcr p15,0,r1,c9,c1,1
	ldr r1,=0x04000033		@ 0: registers and picture memory, 64 MB
	mcr p15,0,r1,c6,c0,0
	ldr r1,=0x0200002B		@ 1: main memory, 4 MB
	mcr p15,0,r1,c6,c1,0
	ldr r1,=0x027FF017		@ 2: its last 4 KB once more, not cached: shared with the other processor
	mcr p15,0,r1,c6,c2,0
	ldr r1,=0x0B00001B		@ 3: fast data memory
	mcr p15,0,r1,c6,c3,0
	ldr r1,=0x01FF801D		@ 4: fast code memory
	mcr p15,0,r1,c6,c4,0
	ldr r1,=0xFFFF001D		@ 5: the console's own program
	mcr p15,0,r1,c6,c5,0
	mov r1,#0
	mcr p15,0,r1,c6,c6,0
	mcr p15,0,r1,c6,c7,0
	mov r1,#0x22			@ cached: 1 and 5
	mcr p15,0,r1,c2,c0,0
	mcr p15,0,r1,c2,c0,1
	mov r1,#0x02			@ writes to 1 are gathered
	mcr p15,0,r1,c3,c0,0
	ldr r1,=0x33333333
	mcr p15,0,r1,c5,c0,2
	mcr p15,0,r1,c5,c0,3
	mrc p15,0,r1,c1,c0,0
	ldr r2,=0x55005
	orr r1,r1,r2
	mcr p15,0,r1,c1,c0,0
	msr cpsr_c,#0xD2
	ldr sp,=0x0B003FA0
	msr cpsr_c,#0xDF
	ldr sp,=0x0B003E00
	ldr r0,=__itcm_from
	ldr r1,=__itcm_start
	ldr r2,=__itcm_end
1:	cmp r1,r2
	ldrlo r3,[r0],#4
	strlo r3,[r1],#4
	blo 1b
	ldr r1,=__bss_start
	ldr r2,=__bss_end
	mov r3,#0
2:	cmp r1,r2
	strlo r3,[r1],#4
	blo 2b
	ldr r1,=0x0B003FFC
	ldr r2,=interrupt
	str r2,[r1]
	ldr r0,=main
	mov lr,pc
	bx r0
3:	b 3b
	.global change
change:	stmfd sp!,{r4-r11,lr}	@ the other thread goes on
	str sp,[r0]
	ldr sp,[r1]
	ldmfd sp!,{r4-r11,pc}
	.section .itcm,"ax"
	.global interrupt, halt, dcflush
interrupt:				@ only the picture's end is switched on: count it
	mov r0,#0x4000000
	ldr r1,[r0,#0x214]
	str r1,[r0,#0x214]
	ldr r2,=vbl
	ldr r3,[r2]
	add r3,r3,#1
	str r3,[r2]
	bx lr
halt:	mov r0,#0
	mcr p15,0,r0,c7,c0,4
	bx lr
dcflush: mov r1,#0			@ writes the whole data cache back and empties it
1:	mov r0,#0
2:	orr r2,r1,r0
	mcr p15,0,r2,c7,c14,2
	add r0,r0,#32
	cmp r0,#0x400
	bne 2b
	adds r1,r1,#0x40000000
	bne 1b
	mov r0,#0
	mcr p15,0,r0,c7,c10,4
	bx lr
	.pool
