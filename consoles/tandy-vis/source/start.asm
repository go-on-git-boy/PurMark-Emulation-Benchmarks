; start.asm : the start of the program at 1000:0100, the clock, and what has to be fast
cpu 286
extern main_c_,tick_c_,_wseg,_wtex,_wtexseg
group DGROUP _TEXT _DATA _BSS
segment _TEXT class=CODE align=16 use16
segment _DATA class=DATA align=2 use16
segment _BSS class=BSS align=2 use16
global _tick
_tick	resw 1
at_	resw 2
segment _TEXT
	resb 100h
..start:
global start
start:	cli
	mov al,80h		; no alarm interrupts (those that can't be held back)
	out 70h,al
	cld
	mov ax,cs
	mov ds,ax
	mov es,ax
	mov ss,ax
	mov sp,0FFF0h
	mov di,_tick wrt DGROUP	; clear the memory behind the program
	mov cx,0FF00h
	sub cx,di
	shr cx,1
	xor ax,ax
	rep stosw
	mov es,ax
	mov word [es:8*4],clock
	mov [es:8*4+2],cs
	mov word [es:2*4],alarm
	mov [es:2*4+2],cs
	mov al,11h		; the interrupts begin at number 8, only the clock's is let in
	out 20h,al
	out 0A0h,al
	mov al,8
	out 21h,al
	mov al,70h
	out 0A1h,al
	mov al,4
	out 21h,al
	mov al,2
	out 0A1h,al
	mov al,1
	out 21h,al
	out 0A1h,al
	mov al,0FEh
	out 21h,al
	mov al,0FFh
	out 0A1h,al
	mov al,36h		; 60 times a second
	out 43h,al
	mov ax,19886
	out 40h,al
	mov al,ah
	out 40h,al
	push ds
	pop es
	sti
	call main_c_
	jmp $
alarm:	iret
clock:	pusha
	push ds
	push es
	mov ax,cs
	mov ds,ax
	mov es,ax
	cld
	inc word [_tick]
	call tick_c_
	mov al,20h
	out 20h,al
	pop es
	pop ds
	popa
	iret
global _rows_,_draw_,_keyed_,_walls_,_bar_,_insb_
_rows_:	push bp			; (seg, from, to, n): lines of 320 points
	mov bp,sp
	push si
	push di
	push ds
	mov ax,0A000h
	mov es,ax
	mov ax,[bp+4]
	mov bx,[bp+6]
	mov di,[bp+8]
	mov dx,[bp+10]
.l:	mov ds,ax
	mov si,bx
	mov cx,160
	rep movsw
	add ax,40
	dec dx
	jnz .l
	pop ds
	pop di
	pop si
	pop bp
	ret
_draw_:	push bp			; (seg, to): a thing's own program
	mov bp,sp
	push di
	push ds
	mov ax,[bp+4]
	mov [at_+2],ax
	mov di,[bp+6]
	mov ax,0A000h
	mov ds,ax
	call far [cs:at_]
	pop ds
	pop di
	pop bp
	ret
_keyed_: push bp		; (seg, from, to, w, h, skip): points, 0 lets through
	mov bp,sp
	push si
	push di
	push ds
	mov ax,0A000h
	mov es,ax
	mov ds,[bp+4]
	mov si,[bp+6]
	mov di,[bp+8]
	mov dx,[bp+12]
	mov bx,320
	sub bx,[bp+10]
.r:	mov cx,[bp+10]
.p:	lodsb
	test al,al
	jz .n
	mov [es:di],al
.n:	inc di
	loop .p
	add di,bx
	add si,[bp+14]
	dec dx
	jnz .r
	pop ds
	pop di
	pop si
	pop bp
	ret
_walls_: push bp		; (n): columns of 4 points
	mov bp,sp
	push si
	push di
	push ds
	mov cx,[bp+4]
	mov es,[_wtexseg]
	mov ax,0A000h
	mov ds,ax
	xor bx,bx
	xor di,di
.c:	mov ax,[cs:bx+_wseg]
	mov [cs:at_+2],ax
	mov si,[cs:bx+_wtex]
	call far [cs:at_]
	add di,4
	inc bx
	inc bx
	loop .c
	pop ds
	pop di
	pop si
	pop bp
	ret
_bar_:	push bp			; (to, n, colour)
	mov bp,sp
	push di
	mov ax,0A000h
	mov es,ax
	mov di,[bp+4]
	mov cx,[bp+6]
	mov al,[bp+8]
	rep stosb
	pop di
	pop bp
	ret
_insb_:	push bp			; (seg, at): 2048 bytes from the disc
	mov bp,sp
	push di
	mov es,[bp+4]
	mov di,[bp+6]
	mov cx,2048
	mov dx,310h
	rep insb
	pop di
	pop bp
	ret
