; reading from the floppy disk by the hardware alone: 77 tracks, 2 sides, 8 sectors of 1024 bytes. DMA channel 2, the controller is asked, no interrupts
out8:	push dx			; al to the controller
	push ax
	mov dx,0x1B8
.w:	in al,dx
	and al,0xC0
	cmp al,0x80
	jne .w
	pop ax
	mov dx,0x1BA
	out dx,al
	pop dx
	ret
in8:	push dx			; one answer of the controller
	mov dx,0x1B8
.w:	in al,dx
	and al,0xC0
	cmp al,0xC0
	jne .w
	mov dx,0x1BA
	in al,dx
	pop dx
	ret
settle:	mov al,8		; waits until the head has arrived
	call out8
	call in8
	mov ah,al
	test al,0x80
	jnz .no
	call in8
	test ah,0x20
	jnz .yes
.no:	mov cx,2000
	loop $
	jmp settle
.yes:	ret
home:	mov al,7
	call out8
	xor al,al
	call out8
	jmp settle
; bx: segment, a multiple of 0x200 (8 KB); ch: track, cl: side
side:	push cx
	mov al,0x0F
	call out8
	mov al,cl
	shl al,2
	call out8
	mov al,ch
	call out8
	call settle
	mov dx,0x161
	mov al,2
	out dx,al
	mov dx,0x162
	mov al,0xFF
	out dx,al
	inc dx
	mov al,0x1F
	out dx,al
	inc dx
	mov ax,bx
	shl ax,4
	out dx,al
	inc dx
	mov al,ah
	out dx,al
	inc dx
	mov al,bh
	shr al,4
	out dx,al
	mov dx,0x16A
	mov al,0x44
	out dx,al
	mov dx,0x16F
	mov al,0x0B
	out dx,al
	pop cx
	push cx
	mov al,0x46
	call out8
	mov al,cl
	shl al,2
	call out8
	mov al,ch
	call out8
	mov al,cl
	call out8
	mov al,1
	call out8
	mov al,3
	call out8
	mov al,8
	call out8
	mov al,0x35
	call out8
	mov al,0xFF
	call out8
	call in8
	mov ah,al
	mov cx,6
.r:	call in8
	loop .r
	pop cx
	and ah,0xC0
	jnz side		; once more
	ret
