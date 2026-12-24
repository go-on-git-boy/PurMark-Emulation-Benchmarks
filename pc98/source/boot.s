# boot.s : the first sector of the disk, loaded to 1FC0:0000. Loads the program to 2000:0100, a sector at a time
.code16
	jmp 1f
	.org 0x20
1:	cli
	xorw %ax,%ax
	movw %ax,%ss
	movw $0x8000,%sp
	sti
	movw $0x2010,%ax
	movw %ax,%es
	movw $SECTORS,%di
	movw $0x0300,%cx	# 1024 bytes a sector, track 0
	movw $0x0002,%dx	# side 0, sector 2
2:	xorw %bp,%bp
	movw $1024,%bx
	movb $0x56,%ah		# read
	movb $0x90,%al		# the first drive
	pushw %cx
	pushw %dx
	pushw %di
	pushw %es
	int $0x1B
	popw %es
	popw %di
	popw %dx
	popw %cx
	jc 2b
	movw %es,%ax
	addw $64,%ax
	movw %ax,%es
	incb %dl
	cmpb $9,%dl
	jb 3f
	movb $1,%dl
	xorb $1,%dh
	jnz 3f
	incb %cl
3:	decw %di
	jnz 2b
	ljmp $0x2000,$0x0100
