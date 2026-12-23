# own small starter: copies the program from the cartridge and jumps to it
.set noreorder
.set noat
.section .text
.globl s
s: lui $8,0xa460
 li $9,0x400
 sw $9,0($8)
 li $9,0x10001000
 sw $9,4($8)
 li $9,SIZE-1
 sw $9,12($8)
1: lw $9,16($8)
 andi $9,$9,3
 bnez $9,1b
 nop
 lui $8,0x8000
 li $9,0x400000
 sw $9,0x318($8)
 ori $8,$8,0x400
 jr $8
 nop
