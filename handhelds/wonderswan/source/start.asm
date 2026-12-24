; start.asm : start of the program and the interrupts. WonderSwan and WonderSwan Color
cpu 186
extern main_c_,vblank_c_,_every
group DGROUP _DATA _BSS
segment _BSS class=BSS align=2 use16
global _tick,_shown_,_ready,_back,_ln,_nxt,_xl,_yl,_lfrom,_maps
_tick	resw 1
_shown_	resw 1
_ready	resb 1
_back	resb 1
_ln	resb 1
lnf	resb 1
_lfrom	resb 2
_maps	resb 2
px	resw 1
py	resw 1
_nxt	resb 146
_xl	resb 292
_yl	resb 292
segment _DATA class=DATA align=2 use16
	resb 80h		; the interrupts and the sound's waves
segment _TEXT class=CODE align=16 use16
..start:
global start
start:	cli
	cld
	xor ax,ax
	mov ss,ax
	mov sp,0E00h
	mov ds,ax
	mov es,ax
	mov di,0		; clear the memory in front of the pictures
	mov cx,0800h
	rep stosw
	mov al,8
	out 0B0h,al		; the interrupts begin at number 8
	mov word [2Ch-4+0],0
	mov word [8*4+4*4],lineint
	mov word [8*4+4*4+2],cs
	mov word [8*4+6*4],vblank
	mov word [8*4+6*4+2],cs
	mov word [px],_xl wrt DGROUP
	mov word [py],_yl wrt DGROUP
	mov byte [lnf],200
	mov al,0FFh
	out 03h,al
	out 0B6h,al
	call main_c_
	jmp $
lineint: push ax
	push bx
	push si
	push ds
	xor ax,ax
	mov ds,ax
	mov bx,ax
	mov bl,[_ln]
	mov si,[px]
	mov al,[si+bx]
	out 10h,al
	mov si,[py]
	mov al,[si+bx]
	out 11h,al
	mov al,[bx+_nxt]
	mov [_ln],al
	dec al
	out 03h,al
	mov al,10h
	out 0B6h,al
	pop ds
	pop si
	pop bx
	pop ax
	iret
vblank:	pusha
	push ds
	push es
	xor ax,ax
	mov ds,ax
	mov es,ax
	cld
	inc word [_tick]
	cmp byte [_ready],0
	je .old
	mov ax,[_tick]
	sub ax,[_shown_]
	cmp al,[_every]
	jb .old
	xor bx,bx
	mov bl,[_back]
	mov al,[bx+_lfrom]
	mov [lnf],al
	mov ax,146
	mul bl
	mov cx,ax
	add ax,_xl wrt DGROUP
	mov [px],ax
	add cx,_yl wrt DGROUP
	mov [py],cx
	xor bl,1
	mov [_back],bl
	mov byte [_ready],2
.old:	mov si,[px]
	mov al,[si]
	out 10h,al
	mov si,[py]
	mov al,[si]
	out 11h,al
	mov al,[lnf]
	mov [_ln],al
	dec al
	out 03h,al
	call vblank_c_
	mov al,40h
	out 0B6h,al
	pop es
	pop ds
	popa
	iret
