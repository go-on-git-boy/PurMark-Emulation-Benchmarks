; start of the 32 bit part and its interrupts
bits 32
extern dos_main,dos_tick,dos_key,__bss,__end
global _notes,quit
section .start
_notes:	times 6 dd 0
	mov	ax,10h
	mov	ds,ax
	mov	es,ax
	mov	ss,ax
	mov	fs,ax
	mov	gs,ax
	mov	esp,stack_top
	mov	edi,__bss
	mov	ecx,__end
	sub	ecx,edi
	shr	ecx,2
	xor	eax,eax
	cld
	rep	stosd
	mov	edi,idt			; all 256 ways in: nothing by default
	mov	ecx,256
	mov	eax,nothing
.a:	call	gate
	loop	.a
	mov	edi,idt+64
	mov	eax,tick
	call	gate
	mov	eax,key
	call	gate
	mov	edi,idt			; faults of the program itself
	mov	eax,broken
	call	gate
	mov	edi,idt+48
	mov	eax,broken
	call	gate
	mov	edi,idt+13*8
	mov	eax,broken
	call	gate
	mov	eax,[_notes+4]
	add	eax,idt
	mov	[idtr+2],eax
	lidt	[idtr]
	fninit
	call	dos_main
quit:	cli
	mov	eax,[esp+4]
	jmp	18h:HOME16
broken:	mov	eax,2
	push	eax
	push	eax
	jmp	quit
gate:	mov	edx,eax
	mov	[edi],ax
	mov	word [edi+2],8
	mov	word [edi+4],8E00h
	shr	edx,16
	mov	[edi+6],dx
	add	edi,8
	ret
tick:	pushad
	cld
	call	dos_tick
	mov	al,20h
	out	20h,al
	popad
	iretd
key:	pushad
	cld
	call	dos_key
	mov	al,20h
	out	20h,al
	popad
	iretd
nothing: iretd
section .data
idtr:	dw	2047
	dd	0
section .bss
alignb 16
idt:	resb	2048
	resb	32768
stack_top:
