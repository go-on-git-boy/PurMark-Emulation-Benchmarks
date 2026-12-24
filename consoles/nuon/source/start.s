; start.s : where the program begins: a stack, empty variables, then C
	.text
	.align.v
	.export	__go
	.import	_start,_stack_,_bss_start,_bss_size
__go:
	mv_s	#_stack_,r31
	mv_s	#_bss_start,r0
	mv_s	#_bss_size,r1
	mv_s	#0,r2
	add	r0,r1
	add	#16368,r31,r31
	and	#-16,r31
`z:	st_s	r2,(r0)
	add	#4,r0
	cmp	r1,r0
	bra	lo,`z
	nop
	nop
	jsr	_start
	nop
	nop
`e:	bra	`e
	nop
	nop
