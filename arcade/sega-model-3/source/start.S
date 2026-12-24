	.section .note.GNU-stack,"",%progbits
/* the first steps on the Model 3 board, from its own program chips: program into the memory, the place for interrupts, arithmetic for broken numbers on */
	.section .boot,"ax"
	.globl _start
_start:	li 3,0x3000
	mtmsr 3
	isync
	lis 4,_load@ha
	addi 4,4,_load@l
	lis 5,_text@ha
	addi 5,5,_text@l
	lis 6,_edata@ha
	addi 6,6,_edata@l
1:	lwz 0,0(4)
	stw 0,0(5)
	addi 4,4,4
	addi 5,5,4
	cmplw 5,6
	blt 1b
	lis 6,_end@ha
	addi 6,6,_end@l
	li 0,0
2:	stw 0,0(5)
	addi 5,5,4
	cmplw 5,6
	blt 2b
	lis 4,vector@ha
	addi 4,4,vector@l
	li 5,0x500
	li 6,(vector_end-vector)/4
	mtctr 6
3:	lwz 0,0(4)
	stw 0,0(5)
	dcbst 0,5
	sync
	icbi 0,5
	addi 4,4,4
	addi 5,5,4
	bdnz 3b
	lis 1,0x007F
	li 0,0
	stwu 0,-32(1)
	li 13,0
	lis 3,board_main@ha
	addi 3,3,board_main@l
	mtsrr0 3
	li 3,0x3000
	ori 3,3,0x8000
	mtsrr1 3
	rfi
vector:	ba on_beat
vector_end:
	.text
on_beat:	stwu 1,-80(1)
	stw 0,8(1)
	stw 3,12(1)
	stw 4,16(1)
	stw 5,20(1)
	stw 6,24(1)
	stw 7,28(1)
	stw 8,32(1)
	stw 9,36(1)
	stw 10,40(1)
	stw 11,44(1)
	stw 12,48(1)
	mflr 0
	stw 0,56(1)
	mfctr 0
	stw 0,60(1)
	mfcr 0
	stw 0,64(1)
	mfxer 0
	stw 0,68(1)
	bl beat
	lwz 0,56(1)
	mtlr 0
	lwz 0,60(1)
	mtctr 0
	lwz 0,64(1)
	mtcr 0
	lwz 0,68(1)
	mtxer 0
	lwz 0,8(1)
	lwz 3,12(1)
	lwz 4,16(1)
	lwz 5,20(1)
	lwz 6,24(1)
	lwz 7,28(1)
	lwz 8,32(1)
	lwz 9,36(1)
	lwz 10,40(1)
	lwz 11,44(1)
	lwz 12,48(1)
	addi 1,1,80
	rfi
