# start.s : loaded to 2000:0100 by the boot sector. The memory after it holds the picture (fs)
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
	sti
	movb $0x0D,%ah		# no text
	int $0x18
	movb $0x42,%ah		# 640 by 200, colours
	movb $0x80,%ch
	int $0x18
	movb $0x40,%ah		# picture on
	int $0x18
	cli
	xorw %ax,%ax
	movw %ax,%gs
	movw $irq2,%gs:0x28
	movw %cs,%gs:0x2A
	inb $2,%al		# the interrupt of the screen only
	movb $0xFB,%al
	outb %al,$2
	sti
	movw %fs,%ax
	addw $0x1000,%ax
	movw %ax,%gs		# a third segment for masks
	calll pc_main
irq2:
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
	outb %al,$0
	popw %es
	popw %ds
	popal
	iretw
