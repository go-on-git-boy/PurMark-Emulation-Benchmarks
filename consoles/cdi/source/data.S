	.section .rodata
	.globl pack_data,pack_end
	.balign 4
pack_data: .incbin "data.bin"
pack_end:
