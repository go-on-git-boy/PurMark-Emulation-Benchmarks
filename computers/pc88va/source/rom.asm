; a start ROM of our own for the PC-88 VA in emulators: sets up the processor's own devices, the picture's timing and the disk drive, then starts the disk. It can do nothing else
	cpu 186
	org 0
	bits 16
go:	cli
	cld
	xor ax,ax
	mov ds,ax
	mov es,ax
	mov ss,ax
	mov sp,0x1000
	mov si,ports
.p:	mov dx,[cs:si]
	mov al,[cs:si+2]
	add si,3
	out dx,al
	cmp si,ports_end
	jne .p
	mov si,sync		; the picture chip: 640 by 400, 24.8 kHz
	mov dx,0x142
	mov al,0x10
	out dx,al
	mov dx,0x146
	mov cx,14
.s:	mov al,[cs:si]
	inc si
	out dx,al
	loop .s
	mov dx,0x1B0
	mov al,1
	out dx,al
	mov dx,0x1B2
	mov al,0x2F
	out dx,al
	mov dx,0x1B6
	mov al,0x90
	out dx,al
	mov al,0x10
	out dx,al
	mov dx,0x1B4
	mov al,0x0B
	out dx,al
	mov bx,40		; the motor needs its time
.m:	mov cx,0xFFFF
	loop $
	dec bx
	jnz .m
	mov al,3
	call out8
	mov al,0xAF
	call out8
	mov al,0x02
	call out8
	call home
	mov bx,0x3000
	mov cx,0
	call side
	jmp 0x3000:0
%include "fdc.inc"
%macro port 2
	dw %1
	db %2
%endmacro
ports:	port 0xFFFC,1
	port 0xFFFB,0x60
	port 0xFFFA,0x88
	port 0xFFF9,0xA0
	port 0xFFFD,7
	port 0x160,1
	port 0x168,0
	port 0x169,0
ports_end:
sync:	db 0x01,0x57,19,0,159,0,13,15,25,8,0x90,0x40,7,8
	times 0xFFF0-($-$$) db 0xFF
	jmp 0xF000:go
	times 0x10000-($-$$) db 0xFF
	times 0x10000 db 0xFF
