; start_ws.asm : start of a WonderSwan game and the interrupt of each new picture
cpu 186
extern game_main_,_ticks,_frames
%ifdef GREY
global _spos_,_sleft_
%endif
group DGROUP _DATA _BSS
segment _BSS class=BSS align=2 use16
global _bss_from
_bss_from:
%ifdef GREY
_lines:	resw 1
_spos_:	resw 2
_sleft_:	resw 2
%endif
segment _DATA class=DATA align=2 use16
	resb 80h		; the interrupts
segment _TEXT class=CODE align=16 use16
..start:
global start
start:	cli
	cld
	xor ax,ax
	mov ss,ax
	mov sp,1600h
	mov ds,ax
	mov es,ax
	mov di,0
	mov cx,0B00h
	rep stosw
	mov al,8
	out 0B0h,al		; the interrupts begin at number 8
%ifdef GREY
	mov word [_lines],LINES
%endif
	mov word [(8+6)*4],vblank
	mov word [(8+6)*4+2],cs
	mov word [(8+7)*4],tick
	mov word [(8+7)*4+2],cs
	sti
	call game_main_
stop:	jmp stop
vblank:	push ax
	push ds
	xor ax,ax
	mov ds,ax
	inc word [_frames]
	mov al,40h
	out 0B6h,al
	pop ds
	pop ax
	iret
tick:	push ax
	push ds
	xor ax,ax
	mov ds,ax
%ifdef GREY
	cmp word [_sleft_],0		; a byte of the recording is left?
	jne .byte
	cmp word [_sleft_+2],0
	je .count
.byte:	sub word [_sleft_],1
	sbb word [_sleft_+2],0
	push bx
	push es
	les bx,[_spos_]
	mov al,[es:bx]
	out 89h,al
	inc word [_spos_]
	jnz .sent
	add word [_spos_+2],1000h
.sent:	pop es
	pop bx
.count:	dec word [_lines]
	jnz .end
	mov word [_lines],LINES
%endif
	inc word [_ticks]
.end:
	mov al,80h
	out 0B6h,al
	pop ds
	pop ax
	iret
