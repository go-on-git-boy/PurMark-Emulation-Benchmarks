; the game's first bytes at 100000: clears its memory in the low 640 KB and goes on in C; the picture interrupt's frame
	bits 32
	section .start
	global _start,irq_picture,irq_other,assets
	extern main,picture_begins,bss_from,bss_to
_start:	cld
	mov edi,bss_from
	mov ecx,bss_to
	sub ecx,edi
	shr ecx,2
	xor eax,eax
	rep stosd
	call main
	jmp $
irq_picture:
	pusha
	cld
	call picture_begins
	popa
	iret
irq_other: iret
	section .rodata
	align 4
assets:	incbin "assets.bin"
	section .note.GNU-stack noalloc noexec nowrite progbits
