; the first sector of the disc: the system ROM (a real one or ours) puts 4 sectors at B0000 and jumps to its fifth byte
	org 0xB0000
	bits 16
	db "IPL4"
	jmp short start
	times 0x20-($-$$) db 0
	dd 0,1		; the UX and Marty look here for a system file and have to find something readable
start:	cli
	mov ax,cs
	mov ds,ax
	o32 lgdt [gdtr-0xB0000]
	mov eax,cr0
	or al,1
	mov cr0,eax
	jmp dword 8:flat
	align 8
gdt:	dq 0,0x00CF9A000000FFFF,0x00CF92000000FFFF
gdtr:	dw 23
	dd gdt
	bits 32
flat:	mov ax,16
	mov ds,ax
	mov es,ax
	mov ss,ax
	mov esp,0xA0000
	mov dx,0x2	; no interrupts until the game wants them
	mov al,0xFF
	out dx,al
	mov dx,0x12
	out dx,al
again:	mov edi,0x100000
	mov esi,32
	mov ecx,SECTORS
	call cdread
	jc again
	jmp 0x100000
%include "cd.inc"
	times 8192-($-$$) db 0
