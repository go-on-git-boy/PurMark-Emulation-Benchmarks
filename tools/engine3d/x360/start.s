	.section .start,"ax"
	.globl _start
_start:	mflr 0
	stwu 1,-64(1)
	bl cmain
1:	b 1b
# this console keeps the ninth and tenth number of a call at another place than our compiler does
	.globl swap_
swap_:	mflr 0
	stwu 1,-160(1)
	stw 0,164(1)
	lwz 11,168(1)
	lwz 12,172(1)
	stw 11,84(1)
	stw 12,92(1)
	bl VdSwap
	lwz 0,164(1)
	mtlr 0
	addi 1,1,160
	blr
	.globl create_
create_:	mflr 0
	stwu 1,-160(1)
	stw 0,164(1)
	lwz 11,168(1)
	stw 11,84(1)
	bl NtCreateFile
	lwz 0,164(1)
	mtlr 0
	addi 1,1,160
	blr
