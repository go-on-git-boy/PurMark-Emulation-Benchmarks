/* The main part starts here at 0x10000 without memory pages. It turns the pages on and goes on at 0x80010000. */
.section .start,"ax"
.globl _start_
_start_:
	xorl %eax, %eax
	movl $0x00002000, %edi          /* page list at 2000, small pages for the first 128 MB at 100000 */
	movl $1024, %ecx
	rep stosl
	movl $0x00100000, %edi
	movl $0x8000, %ecx
	rep stosl
	movl $0x00002000, %edi          /* 32 lists of small pages, filled in later */
	movl $0x00100003, %eax
	movl $32, %ecx
1:	stosl
	addl $0x1000, %eax
	loop 1b
	movl $0x00100000, %edi          /* the first 2 MB stay where they are for now */
	movl $0x00000003, %eax
	movl $512, %ecx
2:	stosl
	addl $0x1000, %eax
	loop 2b
	movl $0x00002800, %edi          /* 64 MB of memory at 80000000 */
	movl $0x00000083, %eax
	movl $16, %ecx
3:	stosl
	addl $0x400000, %eax
	loop 3b
	movl $0x00002F00, %edi          /* F0000000 to FFFFFFFF as it is, not cached */
	movl $0xF000009B, %eax
	movl $64, %ecx
4:	stosl
	addl $0x400000, %eax
	loop 4b
	movl %cr4, %eax
	orl $0x610, %eax                /* big pages, SSE */
	movl %eax, %cr4
	movl $0x00002000, %eax
	movl %eax, %cr3
	movl %cr0, %eax
	orl $0x80000022, %eax
	andl $0x9FFFFFF3, %eax
	movl %eax, %cr0
	movl $5f, %eax
	jmp *%eax
5:	movl $0x80010000, %esp
	fninit
	call _kmain
6:	hlt
	jmp 6b

.text
/* the interrupts: number on the stack, then all registers */
.macro ISR n
.globl _isr\n
_isr\n:
	.if (\n==8)||(\n>=10&&\n<=14)||(\n==17)
	.else
	pushl $0
	.endif
	pushl $\n
	jmp isr_all
.endm
.altmacro
.macro GEN n
	ISR \n
.endm
.set i,0
.rept 64
	GEN %i
	.set i,i+1
.endr
isr_all:
	pushal
	cld
	movl %esp, %ebp
	subl $528, %esp
	andl $-16, %esp
	fxsave (%esp)
	pushl %ebp
	call _trap
	addl $4, %esp
	fxrstor (%esp)
	movl %ebp, %esp
	popal
	addl $8, %esp
	iretl
.data
.globl _isrs
_isrs:
.macro REF n
	.long _isr\n
.endm
.set i,0
.rept 64
	REF %i
	.set i,i+1
.endr
.text
/* void swap(u32* old_esp, u32 new_esp) */
.globl _swap
_swap:
	movl 4(%esp), %eax
	movl 8(%esp), %edx
	pushl %ebp
	pushl %ebx
	pushl %esi
	pushl %edi
	pushl %fs:0
	movl %esp, (%eax)
	movl %edx, %esp
	popl %fs:0
	popl %edi
	popl %esi
	popl %ebx
	popl %ebp
	ret
