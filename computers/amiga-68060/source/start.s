| the game begins here, in the processor's fast memory, with all rights and the system switched off
	.section .start,"ax"
	.globl _start
_start:	move.w #0x2700,%sr
	move.w #0x7FFF,%d0
	move.w %d0,0xDFF09A
	move.w %d0,0xDFF09C
	move.w %d0,0xDFF096
	lea stack_top,%sp
	lea __bss,%a0
	move.l #__bss_n,%d0
1:	clr.l (%a0)+
	subq.l #1,%d0
	bne.s 1b
	lea vectors,%a0
	move.l #older,16(%a0)
	.word 0x4E7B,0x8801		| own table of interrupts: movec a0,vbr
	moveq #0,%d7			| does a 68040 or 68060 work here?
	move.l #0x00FFC020,%d0
	.word 0x4E7B,0x0004		| itt0: programs come from the cache
	tst.l %d7
	bne.s 2f
	.word 0x4E7B,0x0007		| dtt1: everything through the cache, written back late
	move.l #0x0000C040,%d0
	.word 0x4E7B,0x0006		| dtt0: but not the chip memory and the chips
	moveq #0,%d0
	.word 0x4E7B,0x0005
	.word 0x4E7B,0x0003		| no translation of addresses
	.word 0xF4F8			| cpusha bc
	move.l #0xA0808000,%d0
	.word 0x4E7B,0x0002		| cacr
	moveq #1,%d0
	.word 0x4E7B,0x0808		| pcr of the 68060: two instructions at once
	bra.s 3f
2:	move.l #0x3111,%d0
	.word 0x4E7B,0x0002
3:	jsr main
4:	bra.s 4b
older:	moveq #1,%d7			| an instruction this processor doesn't have: the next one
	addq.l #4,2(%sp)
	rte
	.text
	.globl irq_picture,irq_other,fault
fault:	move.w #0x0200,0xDFF100	| shows what went wrong, as numbers in memory at 300
	movem.l %d0-%a7,0x300.w
	move.l (%sp),0x340.w
	move.l 4(%sp),0x344.w
1:	move.w #0xF00,0xDFF180
	bra.s 1b
irq_picture:
	movem.l %d0-%d1/%a0-%a1,-(%sp)
	move.w #0x0070,0xDFF09C
	move.w #0x0070,0xDFF09C
	jsr picture_begins
	movem.l (%sp)+,%d0-%d1/%a0-%a1
irq_other:
	rte
	.bss
	.balign 16
	.globl vectors
vectors: .space 1024
	.section .assets,"a"
	.balign 16
	.globl assets
assets:	.incbin "assets.bin"
