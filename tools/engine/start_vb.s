# start_vb.s : start, the timer's interrupt, the cartridge's data and the vectors. Virtual Boy
	.section .text.start,"ax"
	.global _start
_start:	movhi 0x0501,r0,sp
	addi -16,sp,sp
	movhi hi(__gp),r0,gp
	movea lo(__gp),gp,gp
	movhi 0x0500,r0,r10
	movhi 0x0501,r0,r11
1:	st.w r0,0[r10]
	addi 4,r10,r10
	cmp r11,r10
	bl 1b
	movhi hi(__data_load),r0,r10
	movea lo(__data_load),r10,r10
	movhi hi(__data_start),r0,r11
	movea lo(__data_start),r11,r11
	movhi hi(__data_end),r0,r12
	movea lo(__data_end),r12,r12
2:	cmp r12,r11
	bnl 3f
	ld.w 0[r10],r13
	st.w r13,0[r11]
	addi 4,r10,r10
	addi 4,r11,r11
	br 2b
3:	movhi hi(_main),r0,r10
	movea lo(_main),r10,r10
	jmp [r10]

	.section .text
	.global _timer_irq
_timer_irq:
	addi -80,sp,sp
	st.w r1,0[sp]
	st.w r2,4[sp]
	st.w r5,8[sp]
	st.w r6,12[sp]
	st.w r7,16[sp]
	st.w r8,20[sp]
	st.w r9,24[sp]
	st.w r10,28[sp]
	st.w r11,32[sp]
	st.w r12,36[sp]
	st.w r13,40[sp]
	st.w r14,44[sp]
	st.w r15,48[sp]
	st.w r16,52[sp]
	st.w r17,56[sp]
	st.w r18,60[sp]
	st.w r19,64[sp]
	st.w r31,68[sp]
	st.w r30,72[sp]
	jal _timer_c
	ld.w 0[sp],r1
	ld.w 4[sp],r2
	ld.w 8[sp],r5
	ld.w 12[sp],r6
	ld.w 16[sp],r7
	ld.w 20[sp],r8
	ld.w 24[sp],r9
	ld.w 28[sp],r10
	ld.w 32[sp],r11
	ld.w 36[sp],r12
	ld.w 40[sp],r13
	ld.w 44[sp],r14
	ld.w 48[sp],r15
	ld.w 52[sp],r16
	ld.w 56[sp],r17
	ld.w 60[sp],r18
	ld.w 64[sp],r19
	ld.w 68[sp],r31
	ld.w 72[sp],r30
	addi 80,sp,sp
	reti

	.section .rodata
	.global _filmdata,_musicdata,_voltable
	.balign 4
_filmdata: .incbin "film.bin"
	.balign 4
_musicdata: .incbin "music.bin"
	.balign 4
_voltable: .incbin "volume.bin"

	.section .vec,"ax"
# 0x10: the timer. 0x1F0: the start
	.org 0x10
	movhi hi(_timer_irq),r0,r1
	movea lo(_timer_irq),r1,r1
	jmp [r1]
	.org 0x1F0
	movhi hi(_start),r0,r1
	movea lo(_start),r1,r1
	jmp [r1]
	.org 0x200
