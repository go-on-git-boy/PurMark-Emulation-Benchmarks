/* the board's first steps, from its own program chip: memory windows of the bridge, caches empty, program into the memory */
	.set noreorder
	.section .boot,"ax"
	.globl _start
_start:	li $t0,0x34000000	/* arithmetic for broken numbers on, no interrupts */
	mtc0 $t0,$12
	mtc0 $zero,$13
#ifdef BOARD_vegas
	lui $t0,0xBFA0
#else
	li $t0,0xB4000000	/* the bridge's registers, first place */
	li $t1,0x60
	sw $t1,0x068($t0)	/* and their new one */
	lui $t0,0xAC00
#endif
	la $t2,windows
	la $t3,windows_end
1:	lw $t4,0($t2)
	lw $t5,4($t2)
	addu $t4,$t4,$t0
	sw $t5,0($t4)
	addiu $t2,$t2,8
	bne $t2,$t3,1b
	nop
	mtc0 $zero,$28		/* caches: every line empty */
	mtc0 $zero,$29
	lui $t0,0x8000
	addiu $t1,$t0,0x7FE0
2:	cache 0x08,0($t0)
	cache 0x09,0($t0)
	bne $t0,$t1,2b
	addiu $t0,$t0,32
	mfc0 $t0,$16
	li $t1,-8
	and $t0,$t0,$t1
	ori $t0,$t0,3
	mtc0 $t0,$16
	nop
	nop
	la $t0,_load
	la $t1,_text
	la $t2,_edata
3:	lw $t3,0($t0)
	addiu $t0,$t0,4
	sw $t3,0($t1)
	addiu $t1,$t1,4
	sltu $t3,$t1,$t2
	bnez $t3,3b
	nop
	la $t2,_end
4:	sw $zero,0($t1)
	addiu $t1,$t1,4
	sltu $t3,$t1,$t2
	bnez $t3,4b
	nop
	lui $sp,0x8080
	addiu $sp,$sp,-32
	lui $t0,0x8000		/* what was written goes out to the memory */
	addiu $t1,$t0,0x7FE0
5:	cache 0x01,0($t0)
	bne $t0,$t1,5b
	addiu $t0,$t0,32
	li $t0,0x01000000	/* very small numbers count as zero */
	ctc1 $t0,$31
	la $t0,board_main
	jr $t0
	nop
	.align 2
windows:
#ifdef BOARD_vegas
	.word 0x00,0x000000ED,0x04,0		/* 8 MB of memory */
	.word 0x10,0x1B0000CF,0x14,0		/* board control */
	.word 0x28,0x1B2000CF,0x2C,0
	.word 0x30,0x1B4000EF,0x34,0		/* input and sound chip */
	.word 0x60,0x080000E9,0x64,0		/* cards: their memory */
	.word 0x68,0x100000E9,0x6C,0		/* and their settings */
	.word 0xF0,0x08000006,0xF4,0
	.word 0xF8,0x0000000A,0xFC,0
#else
	.word 0x8,0x0
	.word 0x10,0x7
	.word 0x400,0x0
	.word 0x404,0x7
	.word 0x408,0x8
	.word 0x40c,0xa
	.word 0x18,0x20
	.word 0x20,0x3f
	.word 0x410,0x40
	.word 0x414,0x5f
	.word 0x418,0x60
	.word 0x41c,0x7f
	.word 0x28,0x80
	.word 0x30,0x2f
	.word 0x420,0x0
	.word 0x424,0x1f
	.word 0x428,0x20
	.word 0x42c,0x3f
	.word 0x430,0x40
	.word 0x434,0x5f
	.word 0x38,0xb0
	.word 0x40,0x7f
	.word 0x438,0x60
	.word 0x43c,0x7f
	.word 0x440,0xfc
	.word 0x444,0xff
	.word 0x48,0x50
	.word 0x50,0x5f
	.word 0x58,0x40
	.word 0x60,0x4f
#endif
windows_end:
