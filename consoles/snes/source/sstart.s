	.section .start,"ax",@progbits
	mov x,#0xEF
	mov sp,x
	mov a,#0
	mov 0x10,a
	mov a,#0x0E
	mov 0x11,a
	call main
	stop
