# boot.s : the first thing on the board, at the start of its program chips, own work: sets the memory up, copies the game into it and starts it
	.section .text,"ax"
	.set noreorder
	.set noat
	.globl _start
_start:	lui $8,0x1f80
	lui $9,0x0013
	ori $9,$9,0x243f
	sw $9,0x1010($8)	# the program chips
	li $9,0xb88
	sw $9,0x1060($8)	# size of the memory
	lui $9,0x0003
	ori $9,$9,0x1125
	sw $9,0x1020($8)
	sw $0,0x1074($8)
	mtc0 $0,$12
	lui $8,0xbfc0
	ori $8,$8,0x1000	# the game in the chips
	lui $9,0xa001		# where it runs
	lw $10,-4($8)		# its size
	nop
1:	lw $11,0($8)
	addiu $8,$8,4
	sw $11,0($9)
	addiu $10,$10,-4
	bgtz $10,1b
	addiu $9,$9,4
	lui $2,0xfffe		# the memory for instructions on
	ori $2,$2,0x0130
	lui $3,0x0001
	ori $3,$3,0xe988
	sw $3,0($2)
	lui $8,0x8001
	jr $8
	nop
