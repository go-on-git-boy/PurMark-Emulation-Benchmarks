; boot.asm : stands in for the console's own system program. It reads our program from sector 20 of the disc to 1000:0100 and starts it. nasm -f bin -> 1 MB
cpu 286
org 0
start:	cli
	cld
	xor ax,ax
	mov ss,ax
	mov sp,7C00h
	mov al,80h		; no alarm interrupts
	out 70h,al
	mov al,0Ch
	out 61h,al
	mov dx,310h
	mov si,orders
.o:	cs lodsb
	cmp al,0EEh		; EE: wait for the answer
	je .a
	cmp al,0EFh
	je .r
	out dx,al
	jmp .o
.a:	call answer
	jmp .o
.r:	mov ax,1010h
	mov es,ax
	mov bx,30		; sectors
.s:	inc dx
.w:	in al,dx
	test al,2
	jnz .w
	dec dx
	xor di,di
	mov cx,2048
	rep insb
	mov ax,es
	add ax,128
	mov es,ax
	dec bx
	jnz .s
	jmp 1000h:0100h
answer:	inc dx
.w:	in al,dx
	test al,4
	jnz .w
	dec dx
	in al,dx
	ret
orders: db 40h,0EEh,50h,1,0EEh,90h,1,7,0FFh,0EEh,0C1h,0,2,20h,0,0,30,0EEh,0EFh
	times 0FFF0h-($-$$) db 0FFh
	jmp 0F000h:start
	times 10000h-($-$$) db 0FFh
