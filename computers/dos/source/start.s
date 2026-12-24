# start.s : a .com program. The memory after it holds the picture (fs)
.code16
.section .start,"ax"
	cli
	movw %cs,%ax
	movw %ax,%ds
	movw %ax,%es
	movw %ax,%ss
	movl $0xFFF0,%esp
	addw $0x1000,%ax
	movw %ax,%fs
	movw %ax,%gs
	cld
	movw $_bss_start,%di
	movw $_bss_end,%cx
	subw %di,%cx
	xorb %al,%al
	rep stosb
	movw $0x13,%ax
	int $0x10
	xorw %ax,%ax
	movw %ax,%gs
	movw $irq0,%gs:0x20
	movw %cs,%gs:0x22
	sti
	movw %fs,%ax
	addw $0x1000,%ax
	movw %ax,%gs		# a third segment for masks
	calll pc_main
irq0:
	pushal
	pushw %ds
	pushw %es
	pushw %cs
	popw %ds
	pushw %cs
	popw %es
	cld
	calll timer_
	movb $0x20,%al
	outb %al,$0x20
	popw %es
	popw %ds
	popal
	iretw
