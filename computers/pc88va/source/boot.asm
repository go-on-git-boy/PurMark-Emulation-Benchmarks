; the first sector of the disk: loads the game to 2000 and its packed pictures to 12000, then starts it
	cpu 186
	org 0
	bits 16
	jmp short start
	nop
	times 0x20-($-$$) db 0
start:	cli
	cld
	push cs
	pop ds
	call here
here:	pop si			; wherever it was put: goes on at 7F000
	sub si,here
	mov ax,0x7F00
	mov es,ax
	mov ss,ax
	mov sp,0x1000
	xor di,di
	mov cx,512
	rep movsw
	jmp 0x7F00:moved
moved:	mov ax,0x200
	mov es,ax
	xor di,di
	xor ax,ax
	mov cx,0x8000
	rep stosw
	call home
	mov bx,0x200
	mov cx,1
	mov bp,GAME
.next:	call side
	add bx,0x200
	xor cl,1
	jnz .same
	inc ch
.same:	dec bp
	jnz .more
	mov bx,0x1200
.more:	dec word [cs:parts]
	jnz .next
	mov ax,0x200
	mov ds,ax
	mov es,ax
	mov ss,ax
	mov sp,0xFFFE
	jmp 0x200:0x100
parts:	dw PARTS
%include "fdc.inc"
	times 1024-($-$$) db 0
