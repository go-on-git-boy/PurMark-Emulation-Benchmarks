/* start.S : the processor begins at FFF00100, its countdown calls FFF00900 */
	.section .vec,"ax"
	.org 0x100
	b begin
	.org 0x900
	stwu 1,-96(1)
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
	mfcr 0
	stw 0,52(1)
	mflr 0
	stw 0,56(1)
	mfctr 0
	stw 0,60(1)
	mfxer 0
	stw 0,64(1)
	mfsrr0 0
	stw 0,68(1)
	mfsrr1 0
	stw 0,72(1)
	bl on_time
	lwz 0,72(1)
	mtsrr1 0
	lwz 0,68(1)
	mtsrr0 0
	lwz 0,64(1)
	mtxer 0
	lwz 0,60(1)
	mtctr 0
	lwz 0,56(1)
	mtlr 0
	lwz 0,52(1)
	mtcr 0
	lwz 12,48(1)
	lwz 11,44(1)
	lwz 10,40(1)
	lwz 9,36(1)
	lwz 8,32(1)
	lwz 7,28(1)
	lwz 6,24(1)
	lwz 5,20(1)
	lwz 4,16(1)
	lwz 3,12(1)
	lwz 0,8(1)
	addi 1,1,96
	rfi
begin:	lis 1,0x003F
	ori 1,1,0xFF00
	li 0,0
	stwu 0,-16(1)
	lis 3,__data_start@ha
	addi 3,3,__data_start@l
	lis 4,__data_rom@ha
	addi 4,4,__data_rom@l
	lis 5,__data_end@ha
	addi 5,5,__data_end@l
1:	cmplw 3,5
	bge 2f
	lwz 6,0(4)
	stw 6,0(3)
	addi 3,3,4
	addi 4,4,4
	b 1b
2:	lis 5,__bss_end@ha
	addi 5,5,__bss_end@l
3:	cmplw 3,5
	bge 4f
	stw 0,0(3)
	addi 3,3,4
	b 3b
4:	bl start
5:	b 5b
	.section .pics,"a"
	.incbin "data.bin"
