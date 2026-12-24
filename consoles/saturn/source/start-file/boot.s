! boot.s : what both processors do first. Own work: nothing here is from the console maker's start program
	.section .head,"ax"
	.long _reset
	.long 0x06002000
	.long _reset
	.long 0x06002000
	.rept 124
	.long _hang
	.endr
_reset:	mov.l bcr,r1
	mov.l @r1,r0
	mov.l top,r2
	tst r2,r0
	bf 2f			! bit 15: this is the second processor
	mov.l regs,r3
	mov #5,r4
1:	mov.l @r3+,r1
	mov.l @r3+,r0
	mov.l r0,@r1
	dt r4
	bf 1b
	mov.l sp0,r15
	mov.l go,r0
	jmp @r0
	nop
2:	mov.l reg2,r3
	mov.l @r3+,r1
	mov.l @r3+,r0
	mov.l r0,@r1
	mov.l where,r1		! the game has left its address there
	mov.l @r1,r0
	mov.l spat,r1
	mov.l @r1,r15
	jmp @r0
	nop
_hang:	bra _hang
	nop
	.align 2
bcr:	.long 0xFFFFFFE0
top:	.long 0x8000
sp0:	.long 0x06002000
go:	.long _boot
where:	.long 0x26000250
spat:	.long 0x260002AC
regs:	.long table
reg2:	.long table2
table:	.long 0xFFFFFFE0,0xA55A03F0,0xFFFFFFE4,0xA55A00FC,0xFFFFFFE8,0xA55A5555,0xFFFFFFEC,0xA55A0070,0xFFFFFFF0,0xA55A0008
table2:	.long 0xFFFFFFE0,0xA55A03F0
