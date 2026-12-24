; The DOS half of the program: gets extended memory, puts the 32 bit part there, switches the processor over and back.
; It lies in the same file as the Windows program, as the part that DOS sees.
bits 16
org 0
%define KB 2048
start:	mov	ax,cs
	mov	ds,ax
	mov	[psp],es
	mov	ax,cs			; the free memory after the picture of the program: a place for sound that no 64 K border cuts
	add	ax,(END-start+15)/16
	mov	bx,ax
	and	bx,0FFFh
	cmp	bx,0C00h
	jbe	.fits
	add	ax,1000h
	and	ax,0F000h
.fits:	movzx	eax,ax
	shl	eax,4
	mov	[PAY+8],eax
	mov	si,m_load
	call	print
	smsw	ax
	mov	si,m_v86
	test	al,1
	jnz	near fail
	mov	ax,4300h
	int	2Fh
	mov	si,m_xms
	cmp	al,80h
	jne	near fail
	mov	ax,4310h
	int	2Fh
	mov	[xms],bx
	mov	[xms+2],es
	mov	ah,9
	mov	dx,KB
	call	far [xms]
	mov	si,m_xms
	or	ax,ax
	jz	near fail
	mov	[handle],dx
	mov	[mv.dst],dx
	mov	ah,5
	call	far [xms]
	mov	[mv.src+2],cs
	mov	word [mv.src],PAY
	mov	si,mv
	mov	ah,0Bh
	call	far [xms]
	mov	dx,[handle]
	mov	ah,0Ch
	call	far [xms]
	mov	[base],bx
	mov	[base+2],dx
; what the sound card is set to: BLASTER=A220 I7 D1 H5
	mov	es,[psp]
	mov	es,[es:2Ch]
	xor	di,di
.env:	cmp	byte [es:di],0
	je	.noenv
	mov	si,blaster
	mov	cx,8
	push	di
	repe	cmpsb
	pop	bx
	je	.found
	mov	di,bx
	xor	al,al
	mov	cx,-1
	repne	scasb
	jmp	.env
.found:	mov	al,[es:di]
	or	al,al
	jz	.noenv
	inc	di
	and	al,0DFh
	xor	dx,dx
.num:	mov	cl,[es:di]
	sub	cl,'0'
	jb	.end
	cmp	cl,9
	ja	.end
	shl	dx,4
	or	dl,cl
	inc	di
	jmp	.num
.end:	cmp	al,'A'
	jne	.n1
	mov	[info+12],dx
.n1:	cmp	al,'D'
	jne	.n2
	mov	[info+16],dl
.n2:	cmp	al,'H'
	jne	.found
	mov	[info+20],dl
	jmp	.found
.noenv:	mov	eax,[PAY+8]
	mov	[info+8],eax
	mov	eax,[base]
	mov	[info+4],eax
	mov	dword [mv],24		; the notes for the 32 bit part, over its first words
	mov	word [mv.src],info
	mov	dword [mv.dsto],0
	mov	si,mv
	mov	ah,0Bh
	call	far [xms]
; tables for the processor
	mov	eax,[base]
	mov	[g_code+2],ax
	mov	[g_data+2],ax
	shr	eax,16
	mov	[g_code+4],al
	mov	[g_code+7],ah
	mov	[g_data+4],al
	mov	[g_data+7],ah
	xor	eax,eax
	mov	ax,cs
	shl	eax,4
	mov	[g_c16+2],ax
	mov	[g_d16+2],ax
	mov	ebx,eax
	shr	ebx,16
	mov	[g_c16+4],bl
	mov	[g_d16+4],bl
	add	eax,gdt
	mov	[gdtr+2],eax
	in	al,21h
	mov	[pic],al
	in	al,0A1h
	mov	[pic+1],al
	mov	[oldsp],sp
	mov	[oldss],ss
	mov	[back+2],cs
	cli
	lgdt	[gdtr]
	mov	eax,cr0
	mov	[oldcr0],eax
	or	al,1
	and	eax,0FFFFFFF3h
	mov	cr0,eax
	jmp	dword 8:24		; the 32 bit part starts after its notes
; it comes back here
home:	mov	bx,20h
	mov	ds,bx
	mov	es,bx
	mov	ss,bx
	mov	fs,bx
	mov	gs,bx
	mov	[answer],ax
	mov	eax,[oldcr0]
	mov	cr0,eax
	jmp	far [cs:back]
real:	mov	ax,cs
	mov	ds,ax
	mov	es,ax
	mov	ss,[oldss]
	mov	sp,[oldsp]
	lidt	[idtr]
	mov	al,[pic]
	out	21h,al
	mov	al,[pic+1]
	out	0A1h,al
	mov	al,36h
	out	43h,al
	xor	al,al
	out	40h,al
	out	40h,al
	sti
	mov	dx,[handle]
	mov	ah,0Dh
	call	far [xms]
	mov	dx,[handle]
	mov	ah,0Ah
	call	far [xms]
	mov	si,m_card
	cmp	word [answer],1
	je	fail
	mov	ax,4C00h
	int	21h
fail:	call	print
	mov	ax,4C01h
	int	21h
print:	lodsb
	or	al,al
	jz	.out
	mov	dl,al
	mov	ah,2
	int	21h
	jmp	print
.out:	ret
m_load:	db	'PC 3D Benchmark: getting ready...',13,10,0
m_v86:	db	'It needs plain DOS: start without EMM386 or outside of Windows 3.',13,10,0
m_xms:	db	'It needs 2 MB of extended memory and HIMEM.SYS.',13,10,0
m_card:	db	'In DOS it needs a 3dfx Voodoo Graphics card. In Windows 95 or later any',13,10,'card with OpenGL will do.',13,10,0
blaster: db	'BLASTER='
align 4
mv:	dd	(END-PAY+1)/2*2
	dw	0
.src:	dw	0,0
.dst:	dw	0
.dsto:	dd	0
base:	dd	0
info:	dd	0,0,0,0,0,0
xms:	dd	0
oldcr0:	dd	0
back:	dw	real,0
psp:	dw	0
handle:	dw	0
oldsp:	dw	0
oldss:	dw	0
answer:	dw	0
pic:	dw	0
idtr:	dw	3FFh
	dd	0
gdtr:	dw	gdt.end-gdt-1
	dd	0
align 8
gdt:	dd	0,0
g_code:	dw	0FFFFh,0,9A00h,00CFh
g_data:	dw	0FFFFh,0,9200h,00CFh
g_c16:	dw	0FFFFh,0,9A00h,0
g_d16:	dw	0FFFFh,0,9200h,0
.end:
gdt.end:
align 16
PAY:	incbin	"o/dos32.bin"
END:
