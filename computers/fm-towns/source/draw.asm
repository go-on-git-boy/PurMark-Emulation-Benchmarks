; the two inner loops that draw land and walls, column by column, two points wide
	bits 32
	extern M,land_light,inv,land_height,land_from,land_step,land_to,land_top
	global land_column,wall_column
	HORIZON equ 84
	VIEW equ 208
	section .textd exec alloc nowrite progbits align=16
	section .text
; one column of the land from near to far. A place on the map: y in the upper 16 bits, x in the lower, 8 bits of each behind the point
land_column:
	push ebx
	push esi
	push edi
	push ebp
	mov edx,[land_from]
	mov esi,[land_step]
	mov edi,[land_to]	; the row below the last one drawn
	mov ebx,HORIZON-VIEW	; how far above the horizon it's drawn already
	xor ebp,ebp
%macro PART_OF_WAY 2	; up to this step, in this light
%%step:	mov eax,edx
	mov cl,ah
	shr eax,16
	mov al,cl
	movzx eax,word [M+eax*2]
	add edx,esi
	movzx ecx,ah
	sub ecx,[land_height]
	imul ecx,[inv+ebp*4]
	sar ecx,16
	cmp ecx,ebx
	jle %%on
	and eax,63
	mov eax,[land_light+%2*256+eax*4]
	cmp ecx,HORIZON
	jge near %%last
	sub ebx,ecx
%%row:	sub edi,512
	mov [edi],eax
	inc ebx
	jnz %%row
	mov ebx,ecx
%%on:	inc ebp
	cmp ebp,%1
	jb %%step
	section .textd
%%last:	mov ecx,HORIZON
	jmp last_rows
	section .text
%endmacro
	PART_OF_WAY 5,0
	PART_OF_WAY 10,1
	add esi,esi
	PART_OF_WAY 18,2
	PART_OF_WAY 26,3
	add esi,esi
	PART_OF_WAY 34,4
	PART_OF_WAY 42,5
	add esi,esi
	PART_OF_WAY 48,6
	PART_OF_WAY 54,7
	jmp land_done
last_rows: cmp ebx,ecx
	jge land_done
	sub edi,512
	mov [edi],eax
	inc ebx
	jmp last_rows
land_done: mov eax,HORIZON
	sub eax,ebx
	mov [land_top],eax
	pop ebp
	pop edi
	pop esi
	pop ebx
	ret
; wall_column(to, texture, light, count, from, step): from and step in 16 bits behind the point
wall_column:
	push ebx
	push esi
	push edi
	push ebp
	mov edi,[esp+20]
	mov esi,[esp+24]
	mov ebp,[esp+28]
	mov ecx,[esp+36]
	mov edx,[esp+40]
	ror ecx,16		; the point below, what's behind it above
	ror edx,16
	xor ebx,ebx
.eight:	sub dword [esp+32],8
	js .rest
%macro TEXEL 1
	mov bl,cl
	add ecx,edx
	adc ecx,0
	mov bl,[esi+ebx]
	mov eax,[ebp+ebx*4]
	mov [edi+%1*512],eax
%endmacro
%assign k 0
%rep 8
	TEXEL k
%assign k k+1
%endrep
	add edi,8*512
	jmp .eight
.rest:	add dword [esp+32],8
	jz .out
.one:	TEXEL 0
	add edi,512
	dec dword [esp+32]
	jnz .one
.out:	pop ebp
	pop edi
	pop esi
	pop ebx
	ret
	section .note.GNU-stack noalloc noexec nowrite progbits
