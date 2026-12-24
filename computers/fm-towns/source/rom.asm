; FMT_SYS.ROM of our own: starts a disc, nothing else. 256 KB, the last 32 KB are what the processor sees at F8000
	bits 16
	org 0
	times 0x38000 db 0xFF
	section low vstart=0 start=0x38000
go:	cli
	xor ax,ax
	mov ss,ax
	mov sp,0x7000
	mov dx,0x4EC	; sound stays off until a program wants it
	out dx,al
again:	mov ax,0xB000
	mov es,ax
	mov edi,0xB0000
	xor esi,esi
	mov ecx,4
	call cdread
	jc again
	cmp dword [es:0],"IPL4"
	jne again
	mov bx,0xC0	; where the start came from
	jmp 0xB000:4
%include "cd.inc"
	times 0x7FF0-($-$$) db 0xFF
	jmp 0xF800:0
	times 0x8000-($-$$) db 0xFF
