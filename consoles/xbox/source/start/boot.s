/* The first 512 bytes that run (end of the memory map): from 16 to 32 bits, then into the flash memory. */
.section .text
.globl _boot
_boot:
.code16
	cli
	lgdtl %cs:(gdtr-_boot+0xFE00)
	movl %cr0, %eax
	orb $1, %al
	andl $0x9FFFFFFF, %eax
	movl %eax, %cr0
	ljmpl $8, $(0xFFFFFE00+(flat-_boot))
.code32
flat:
	movw $16, %ax
	movw %ax, %ds
	movw %ax, %es
	movw %ax, %ss
	movw %ax, %fs
	movw %ax, %gs
	movl $0x00008000, %esp
	/* bridge and memory pages first: PCI set-up is in the main part. The flash memory starts at FFFC0000 */
	movl $0xFFFC0000, %esi
	movl $0x00010000, %edi
	movl $(0x3F000/4), %ecx
	cld
	rep movsl
	movl $0x00010000, %eax
	jmp *%eax
.balign 8
gdt:	.quad 0
	.quad 0x00CF9B000000FFFF
	.quad 0x00CF93000000FFFF
gdtr:	.word 23
	.long 0xFFFFFE00+(gdt-_boot)
.org 0x1F0
.code16
	jmp _boot
.org 0x200
