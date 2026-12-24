; start.asm : the start of the program, its interrupts and everything that has to be quick
	cpu 186
	bits 16
%define PITCH 640
%define HALF 64000		; the first 100 lines of a page; the rest begins 4000 paragraphs later
extern main_,timer_,_STEP_FOG,_LAND_C
group DGROUP _TEXT CONST CONST2 _DATA _BSS
segment _BSS class=BSS align=2 use16
global _flip,_shown,_col_dx,_col_dy,_proj,_cam,_g1,_g2
_flip	resw 1			; 1: show the other page at the next picture
_shown	resw 1			; where it begins: 0 or 2 (20000h)
_cam	resw 1
_g1	resw 1			; segments for the routines below
_g2	resw 1
_col_dx	resw 160
_col_dy	resw 160
_proj	resb 48*256		; for each step and each height: the line it is seen on
segment CONST class=DATA align=2 use16
segment CONST2 class=DATA align=2 use16
segment _DATA class=DATA align=2 use16
segment _TEXT class=CODE align=16 use16
	resb 100h
..start:
	cli
	mov ax,cs
	mov ds,ax
	mov es,ax
	mov ss,ax
	mov sp,0xFFFE
	xor ax,ax
	mov es,ax
	mov cx,256		; every interrupt nobody wants
	xor di,di
.v:	mov word [es:di],nothing
	mov [es:di+2],cs
	add di,4
	loop .v
	mov word [es:0x0A*4],picture
	mov word [es:0x15*4],timer
	push cs
	pop es
	jmp main_
nothing: iret

picture: push ax
	push bx
	push dx
	push ds
	mov ax,cs
	mov ds,ax
	cmp word [_flip],0
	je .no
	mov dx,0x210		; the upper bits of where the picture begins
	mov ax,[_shown]
	xor ax,2
	mov [_shown],ax
	out dx,ax
	mov word [_flip],0
.no:	mov dx,0x188
	mov al,0x20
	out dx,al
	pop ds
	pop dx
	pop bx
	pop ax
	iret

timer:	pusha
	push ds
	push es
	mov ax,cs
	mov ds,ax
	mov es,ax
	cld
	call timer_
	mov dx,0x184
	mov al,0x20
	out dx,al
	mov dx,0x188
	out dx,al
	pop es
	pop ds
	popa
	iret

; void unpack(u16 from, u16 to, u16 size (0: 65536)) : ax, dx, bx
global unpack_
unpack_: push ds
	push es
	push si
	push di
	push cx
	push bp
	mov ds,ax
	mov es,dx
	xor si,si
	xor di,di
	mov bp,bx
.next:	lodsb
	mov bl,al
	shr al,4
	xor ah,ah
	mov cx,ax
	call .long
	rep movsb
	cmp di,bp
	je .done
	lodsw
	mov dx,ax
	mov al,bl
	and al,15
	xor ah,ah
	mov cx,ax
	call .long
	add cx,4
	push ds
	push si
	mov si,es
	mov ds,si
	mov si,di
	sub si,dx
	rep movsb
	pop si
	pop ds
	cmp di,bp
	jne .next
.done:	pop bp
	pop cx
	pop di
	pop si
	pop es
	pop ds
	ret
.long:	cmp al,15
	jne .ok
.l:	lodsb
	xor ah,ah
	add cx,ax
	cmp al,255
	je .l
.ok:	push si			; the source may be longer than its segment reaches
	pop ax
	cmp ah,0x80
	jb .r
	sub si,0x8000
	mov ax,ds
	add ax,0x800
	mov ds,ax
.r:	ret

; void paint(u16 from seg, u16 to seg, const u16* colours, u16 n) : ax, dx, bx, cx. n points from 8 to 16 bits, n up to 32768
global paint_
paint_:	push ds
	push es
	push si
	push di
	push bp
	mov ds,ax
	mov es,dx
	mov [cs:.m+3],bx
	xor si,si
	xor di,di
.p:	lodsb
	xor ah,ah
	mov bx,ax
	add bx,bx
.m:	mov ax,[cs:bx+0x1234]
	stosw
	loop .p
	pop bp
	pop di
	pop si
	pop es
	pop ds
	ret

; void land(u16 page seg) : the land, 160 columns of two points. _g1 heights, _g2 colours; x and y in dx, bx (8.8)
global land_
land_:	pusha
	push ds
	push es
	mov [.x],dx
	mov [.y],bx
	mov [.top],ax
	add ax,4000
	mov [.low],ax
	mov al,[_cam]
	mov [.i3+1],al
	mov [.j3+1],al
	mov [.k3+1],al
	mov ax,[_g1]
	mov [.heights],ax
	mov ax,[_g2]
	mov [.colours],ax
	mov word [.col],0
	mov ds,[_g1]
.column: mov bx,[cs:.col]
	mov ax,[cs:_col_dx+bx]
	mov [cs:.i1+2],ax
	mov cx,ax
	add cx,cx
	mov [cs:.j1+2],cx
	add cx,cx
	mov [cs:.k1+2],cx
	imul dx,ax,11		; the first 11 places are below the picture
	add dx,[cs:.x]
	mov ax,[cs:_col_dy+bx]
	mov [cs:.i2+2],ax
	mov cx,ax
	add cx,cx
	mov [cs:.j2+2],cx
	add cx,cx
	mov [cs:.k2+2],cx
	imul cx,ax,11
	add cx,[cs:.y]
	mov di,HALF-PITCH
	add di,bx
	add di,bx
	mov es,[cs:.low]
	mov bp,_proj
	mov byte [cs:.line],200
	mov byte [cs:.i4+1],200
.istep:
.i1:	add dx,0x1234
.i2:	add cx,0x1234
	mov bl,dh
	mov bh,ch
.i3:	mov al,0
	sub al,[bx]
	xor ah,ah
	mov si,ax
	mov al,[bp+si]		; the stack is in the program's own segment
.i4:	cmp al,0
	jnb .in
	mov [cs:.i4+1],al
	call .draw
.in:	add bp,256
	cmp bp,_proj+16*256
	jne .istep
	mov al,[cs:.line]
	mov [cs:.j4+1],al
.jstep:
.j1:	add dx,0x1234
.j2:	add cx,0x1234
	mov bl,dh
	mov bh,ch
.j3:	mov al,0
	sub al,[bx]
	xor ah,ah
	mov si,ax
	mov al,[bp+si]		; the stack is in the program's own segment
.j4:	cmp al,0
	jnb .jn
	mov [cs:.j4+1],al
	call .draw
.jn:	add bp,256
	cmp bp,_proj+32*256
	jne .jstep
	mov al,[cs:.line]
	mov [cs:.k4+1],al
.kstep:
.k1:	add dx,0x1234
.k2:	add cx,0x1234
	mov bl,dh
	mov bh,ch
.k3:	mov al,0
	sub al,[bx]
	xor ah,ah
	mov si,ax
	mov al,[bp+si]		; the stack is in the program's own segment
.k4:	cmp al,0
	jnb .kn
	mov [cs:.k4+1],al
	call .draw
.kn:	add bp,256
	cmp bp,_proj+48*256
	jne .kstep
.sky:	add word [cs:.col],2
	cmp word [cs:.col],320
	jne .column
	pop es
	pop ds
	popa
	ret
.draw:	push dx
	push cx			; al: the new line, .line: the old one
	mov cl,[cs:.line]
	mov [cs:.line],al
	mov dl,al
	mov ds,[cs:.colours]
	mov bl,[bx]		; twice the colour's number
	mov ds,[cs:.heights]
	xor bh,bh
	mov ax,bp
	sub ax,_proj
	mov al,ah
	xor ah,ah
	mov si,ax
	add si,si
	add bx,[cs:_STEP_FOG+si]
	mov ax,[cs:_LAND_C+bx]
	cmp cl,100
	jbe .one
	cmp dl,100
	jae .one
	push dx
	sub cl,100
	call .rows
	pop dx
	mov es,[cs:.top]
	add di,HALF
	mov cl,100
.one:	sub cl,dl
	jz .drawn
	call .rows
.drawn:	cmp dl,100		; exactly at the border: the next one goes on above
	jne .d2
	mov si,es
	cmp si,[cs:.low]
	jne .d2
	mov es,[cs:.top]
	add di,HALF
.d2:	pop cx
	pop dx
	ret
.rows:	xor ch,ch		; cx lines of two points from es:di upwards
	shr cx,1
	jnc .r2
	mov [es:di],ax
	mov [es:di+2],ax
	sub di,PITCH
	jcxz .r9
.r2:	shr cx,1
	jnc .r4
	mov [es:di],ax
	mov [es:di+2],ax
	mov [es:di-PITCH],ax
	mov [es:di-PITCH+2],ax
	sub di,2*PITCH
	jcxz .r9
.r4:	mov [es:di],ax
	mov [es:di+2],ax
	mov [es:di-PITCH],ax
	mov [es:di-PITCH+2],ax
	mov [es:di-2*PITCH],ax
	mov [es:di-2*PITCH+2],ax
	mov [es:di-3*PITCH],ax
	mov [es:di-3*PITCH+2],ax
	sub di,4*PITCH
	loop .r4
.r9:	ret
.x	dw 0
.y	dw 0
.top	dw 0
.low	dw 0
.col	dw 0
.heights dw 0
.colours dw 0
.line	dw 0

; void span(u16 es, u16 di, u16 n) with _sp_* : a line of the road, n points: texture row of 256 points at _g1:sp_row, u (8.8) in sp_u, sp_du each point, colours sp_map
segment _BSS
global _sp_u,_sp_du,_sp_row,_sp_map
_sp_u	resw 1
_sp_du	resw 1
_sp_row	resw 1
_sp_map	resw 1
segment _TEXT
global span1_,span2_
span1_:	push ds
	push es
	push si
	push di
	push bp
	push cx
	mov es,ax
	mov di,dx
	mov cx,bx
	mov dx,[_sp_u]
	mov bp,[_sp_du]
	mov si,[_sp_row]
	mov ax,[_sp_map]
	mov [cs:.m0+3],ax
	mov [cs:.m1+3],ax
	mov [cs:.m2+3],ax
	mov [cs:.m3+3],ax
	mov ds,[_g1]
	xor bh,bh
	mov [cs:.left],cx
	shr cx,2
	jcxz .few
.p:	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m0:	mov ax,[cs:bx+0x1234]
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m1:	mov ax,[cs:bx+0x1234]
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m2:	mov ax,[cs:bx+0x1234]
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m3:	mov ax,[cs:bx+0x1234]
	stosw
	loop .p
.few:	mov cx,[cs:.left]
	and cx,3
	jz .end
	mov ax,[cs:_sp_map]
	mov [cs:.m4+3],ax
.q:	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m4:	mov ax,[cs:bx+0x1234]
	stosw
	loop .q
.end:	jmp span_end
.left	dw 0
span2_:	push ds			; the same, but n pairs of equal points
	push es
	push si
	push di
	push bp
	push cx
	mov es,ax
	mov di,dx
	mov cx,bx
	mov dx,[_sp_u]
	mov bp,[_sp_du]
	mov si,[_sp_row]
	mov ax,[_sp_map]
	mov [cs:.m0+3],ax
	mov [cs:.m1+3],ax
	mov [cs:.m2+3],ax
	mov [cs:.m3+3],ax
	mov ds,[_g1]
	xor bh,bh
	mov [cs:.left],cx
	shr cx,2
	jcxz .few
.p:	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m0:	mov ax,[cs:bx+0x1234]
	stosw
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m1:	mov ax,[cs:bx+0x1234]
	stosw
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m2:	mov ax,[cs:bx+0x1234]
	stosw
	stosw
	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m3:	mov ax,[cs:bx+0x1234]
	stosw
	stosw
	loop .p
.few:	mov cx,[cs:.left]
	and cx,3
	jz .end
	mov ax,[cs:_sp_map]
	mov [cs:.m4+3],ax
.q:	mov bl,dh
	add dx,bp
	mov bl,[si+bx]
.m4:	mov ax,[cs:bx+0x1234]
	stosw
	stosw
	loop .q
.end:	jmp span_end
.left	dw 0
span_end: pop cx
	pop bp
	pop di
	pop si
	pop es
	pop ds
	ret

; void wall(u16 page seg, u16 x*4, u16 h) with _g1: segment of the wall in its light, _sp_row: its column, _sp_du: step (8.8 in points): a column of two points, h lines around the middle
global wall_
wall_:	push ds
	push es
	push si
	push di
	push bp
	push cx
	mov [cs:.page],ax
	mov di,dx
	mov bp,[_sp_du]
	mov si,[_sp_row]
	mov cx,bx
	shr cx,1		; the lower half first, from the middle down
	cmp cx,100
	jbe .c
	mov cx,100
.c:	mov [cs:.n],cx
	mov ds,[_g1]
	add ax,4000
	mov es,ax
	push di
	mov dx,32*512
	call .run
	pop di
	mov es,[cs:.page]
	add di,HALF-PITCH
	mov cx,[cs:.n]
	mov dx,32*512
	neg bp
	add dx,bp
	jmp .up
.back:	pop cx
	pop bp
	pop di
	pop si
	pop es
	pop ds
	ret
.run:	shr cx,1
	jnc .p2
	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	add di,PITCH-4
	add dx,bp
.p2:	jcxz .p9
.p:	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	add di,PITCH-4
	add dx,bp
	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	add di,PITCH-4
	add dx,bp
	loop .p
.p9:	ret
.up:	shr cx,1
	jnc .q2
	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	sub di,PITCH+4
	add dx,bp
.q2:	jcxz .q9
.q:	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	sub di,PITCH+4
	add dx,bp
	mov bl,dh
	and bx,0x7E
	mov ax,[si+bx]
	stosw
	stosw
	sub di,PITCH+4
	add dx,bp
	loop .q
.q9:	jmp .back
.page	dw 0
.n	dw 0

; void floors(u16 page seg, u16 line below the middle, u16 light seg) with x, y (8.8 of the picture's 64 points) and steps: one line of the floor and one of the ceiling, 160 pairs
segment _BSS
global _fl_x,_fl_y,_fl_dx,_fl_dy
_fl_x	resw 1
_fl_y	resw 1
_fl_dx	resw 1
_fl_dy	resw 1
segment _TEXT
global floors_
floors_: push ds
	push es
	push si
	push di
	push bp
	push cx
	mov [cs:.page],ax
	mov [cs:.light],bx
	mov ax,PITCH
	mul dx
	mov di,ax		; the floor's line in the lower half
	mov ax,HALF-PITCH
	sub ax,di
	mov [cs:.d+1],ax
	mov ax,[_fl_dx]
	mov [cs:.a0+2],ax
	mov [cs:.a1+2],ax
	mov [cs:.a2+2],ax
	mov [cs:.a3+2],ax
	mov ax,[_fl_dy]
	mov [cs:.b0+2],ax
	mov [cs:.b1+2],ax
	mov [cs:.b2+2],ax
	mov [cs:.b3+2],ax
	mov dx,[_fl_x]
	mov si,[_fl_y]
	mov ax,[cs:.page]
	add ax,4000
	mov es,ax
	mov ds,bx
	mov cx,40
	push cx
	push di
	push dx
	push si
	mov ax,0
	call .line
	pop si
	pop dx
	pop di
	pop cx
	mov es,[cs:.page]
.d:	mov di,0x1234
	mov ax,128
	call .line
	jmp span_end
.line:	mov [cs:.t0+2],ax
	mov [cs:.t1+2],ax
	mov [cs:.t2+2],ax
	mov [cs:.t3+2],ax
.l:	mov bx,si		; y: 6 bits, x: 6 bits
	mov bl,dh
	and bx,0x3F7E
.t0:	mov ax,[bx+0x1234]
	stosw
	stosw
.a0:	add dx,0x1234
.b0:	add si,0x1234
	mov bx,si		; y: 6 bits, x: 6 bits
	mov bl,dh
	and bx,0x3F7E
.t1:	mov ax,[bx+0x1234]
	stosw
	stosw
.a1:	add dx,0x1234
.b1:	add si,0x1234
	mov bx,si		; y: 6 bits, x: 6 bits
	mov bl,dh
	and bx,0x3F7E
.t2:	mov ax,[bx+0x1234]
	stosw
	stosw
.a2:	add dx,0x1234
.b2:	add si,0x1234
	mov bx,si		; y: 6 bits, x: 6 bits
	mov bl,dh
	and bx,0x3F7E
.t3:	mov ax,[bx+0x1234]
	stosw
	stosw
.a3:	add dx,0x1234
.b3:	add si,0x1234
	loop .l
	ret
.page	dw 0
.light	dw 0
