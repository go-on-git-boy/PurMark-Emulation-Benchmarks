/* start.S : the start in ROM (own work): copies the game to memory; the interrupt of the screen */
	.set noreorder
	.set noat
	.globl _start
_start:	li $8,0x34400000 /* both halves of the calculator, start addresses of interrupts in ROM */
	mtc0 $8,$12
	nop
	mfc0 $8,$16
	nop
	ori $8,3
	mtc0 $8,$16
	nop
	nop
	mtc0 $0,$13
	lui $8,0xBFC1
	la $9,_from
	la $10,_to
1:	lw $11,0($8)
	addiu $8,4
	sw $11,0($9)
	addiu $9,4
	bne $9,$10,1b
	nop
	la $10,_end
2:	sw $0,0($9)
	addiu $9,4
	bne $9,$10,2b
	nop
	lui $29,0x80F0
	la $8,board_main
	jr $8
	nop
	.org 0x380
	lui $27,0x80EF
	sw $1,0($27)
	sw $2,4($27)
	sw $3,8($27)
	sw $4,12($27)
	sw $5,16($27)
	sw $6,20($27)
	sw $7,24($27)
	sw $8,28($27)
	sw $9,32($27)
	sw $10,36($27)
	sw $11,40($27)
	sw $12,44($27)
	sw $13,48($27)
	sw $14,52($27)
	sw $15,56($27)
	sw $24,60($27)
	sw $25,64($27)
	sw $31,68($27)
	mflo $8
	mfhi $9
	sw $8,72($27)
	sw $9,76($27)
	sw $29,80($27)
	sw $28,84($27)
	ori $29,$27,0
	addiu $29,-64
	la $8,beat
	jalr $8
	nop
	lui $27,0x80EF
	lw $8,72($27)
	lw $9,76($27)
	mtlo $8
	mthi $9
	lw $1,0($27)
	lw $2,4($27)
	lw $3,8($27)
	lw $4,12($27)
	lw $5,16($27)
	lw $6,20($27)
	lw $7,24($27)
	lw $8,28($27)
	lw $9,32($27)
	lw $10,36($27)
	lw $11,40($27)
	lw $12,44($27)
	lw $13,48($27)
	lw $14,52($27)
	lw $15,56($27)
	lw $24,60($27)
	lw $25,64($27)
	lw $31,68($27)
	lw $29,80($27)
	lw $28,84($27)
	nop
	.set mips3
	eret
	nop
