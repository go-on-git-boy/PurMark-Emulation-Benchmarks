; the first sector of the disk: loads the packed game above 1 MB, 8 sectors of 1024 bytes at a time, unpacks it to 100000 and jumps there
	org 0
	bits 16
	jmp short start
	times 0x20-($-$$) db 0
start:	cli
	xor ax,ax
	mov ss,ax
	mov sp,0x7FF0
	mov ax,cs
	mov ds,ax
	mov es,ax
	xor ebx,ebx
	mov bx,cs
	shl ebx,4
	mov [base],ebx
	lea eax,[ebx+gdt]
	mov [gdtr+2],eax
	add [far32],ebx
	xor al,al
	out 0xF2,al		; the 21st address line
	sti
	mov ah,0x0C		; text on, nothing of it is written
	int 0x18
again:	mov cx,[track]
	mov dx,[side]
	mov ax,0x2000
	mov es,ax
	xor bp,bp
	mov bx,8192
	mov ax,0x5690		; read, first drive
	push ds
	int 0x1B
	pop ds
	jc again
	cli
	o32 lgdt [gdtr]
	mov eax,cr0
	or al,1
	mov cr0,eax
	jmp short $+2
	mov ax,16
	mov ds,ax
	mov es,ax
	cld
	mov edi,[cs:dest]
	mov esi,0x20000
	mov ecx,2048
	a32 rep movsd
	mov ax,24		; limits as they were
	mov ds,ax
	mov es,ax
	mov eax,cr0
	and al,0xFE
	mov cr0,eax
	jmp short $+2
	mov ax,cs
	mov ds,ax
	mov [dest],edi
	sti
	xor byte [side+1],1
	jnz more
	inc byte [track]
more:	dec word [parts]
	jnz again
	mov ah,0x0D		; text off
	int 0x18
	mov ax,0x4200		; 640 by 400
	mov ch,0xC0
	int 0x18
	mov ah,0x40
	int 0x18
	cli
	o32 lgdt [gdtr]
	mov eax,cr0
	or al,1
	mov cr0,eax
	jmp far dword [far32]
	align 4
far32:	dd flat
	dw 8
base:	dd 0
dest:	dd PACKED
track:	dw 0x0300
side:	dw 0x0101
parts:	dw PARTS
	align 8
gdt:	dq 0,0x00CF9A000000FFFF,0x00CF92000000FFFF,0x000092000000FFFF
gdtr:	dw 31
	dd 0
	bits 32
flat:	mov ax,16
	mov ds,ax
	mov es,ax
	mov fs,ax
	mov gs,ax
	mov ss,ax
	mov esp,0x9F000
	call here
here:	pop eax
	sub eax,here
	mov edi,0x600		; the game's own table lies where nothing of this sector is
	lea esi,[eax+gdt]
	mov ecx,8
	rep movsd
	mov word [0x5F0],31
	mov dword [0x5F2],0x600
	lgdt [0x5F0]
	; unpack: a byte with two sizes, letters, a distance back; more bytes follow a size of 15
	mov esi,PACKED
	mov edi,0x100000
next:	movzx edx,byte [esi]
	inc esi
	mov ecx,edx
	shr ecx,4
	call size
	rep movsb
	cmp edi,GAME_END
	jae near done
	movzx ebx,word [esi]
	add esi,2
	mov ecx,edx
	and ecx,15
	call size
	add ecx,4
	push esi
	mov esi,edi
	sub esi,ebx
	rep movsb
	pop esi
	jmp next
size:	cmp ecx,15
	jne .out
.on:	movzx eax,byte [esi]
	inc esi
	add ecx,eax
	cmp al,255
	je .on
.out:	ret
done:	jmp 8:0x100000
	times 1024-($-$$) db 0
