; reads sectors by the drive's own registers, polled: the same for the start ROM (16 bits) and the disc's start (32 bits)
; EDI = where to, a plain address; ESI = first sector, ECX = how many. The DMA chip carries the bytes. Nothing here needs a system ROM
%macro WAITBIT 1
%%w: in al,dx
	test al,%1
	jz %%w
%endmacro
msf:	; EAX = sector : writes minute, second, picture as two decimal digits each
	add eax,150
	xor edx,edx
	mov ebx,75
	div ebx
	push dx
	xor edx,edx
	mov ebx,60
	div ebx
	push dx
	call .bcd
	pop ax
	call .bcd
	pop ax
.bcd:	aam
	shl ah,4
	or al,ah
	mov dx,0x4C4
	out dx,al
	ret
cdread:	mov dx,0xA0		; the DMA chip: start afresh, all channels closed
	mov al,1
	out dx,al
	mov dx,0xAF
	mov al,15
	out dx,al
	mov dx,0xA8
	mov al,0x20
	out dx,al
	inc dx
	xor al,al
	out dx,al
	mov dx,0x4C0
	mov al,0xC0
	out dx,al
	WAITBIT 1
	mov eax,esi
	call msf
	lea eax,[esi+ecx-1]
	call msf
	mov dx,0x4C4
	xor al,al
	out dx,al
	out dx,al
	mov dx,0x4C2
	mov al,0x22
	out dx,al
.packet: mov dx,0x4C0
	WAITBIT 2
	mov dx,0x4C2
	in al,dx
	mov ah,al
	in al,dx
	in al,dx
	in al,dx
	mov dx,0x4C0
	mov al,0x80
	out dx,al
	cmp ah,0x06
	je .done
	cmp ah,0x21
	je .bad
	cmp ah,0x22
	jne .packet
	mov dx,0xA1		; channel 3: 2048 bytes to EDI
	mov al,3
	out dx,al
	inc dx
	mov al,0xFF
	out dx,al
	inc dx
	mov al,7
	out dx,al
	mov eax,edi
%rep 4
	inc dx
	out dx,al
	shr eax,8
%endrep
	mov dx,0xAA
	mov al,0x44
	out dx,al
	mov dx,0xAF
	mov al,7
	out dx,al
	add edi,2048
	mov dx,0x4C6
	mov al,0x10
	out dx,al
	mov dx,0x4C0
.busy:	in al,dx
	test al,0x10
	jnz .busy
	mov al,0x40
	out dx,al
	jmp .packet
.done:	clc
	ret
.bad:	stc
	ret
