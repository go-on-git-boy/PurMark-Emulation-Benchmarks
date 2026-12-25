; order.asm : where the parts of the program go
	SECTION code_start
	ORG 0x2200
	SECTION tables_page
	SECTION shapes_page
	SECTION code_compiler
	SECTION code_l_sccz80
	SECTION code_l
	SECTION code_crt0_sccz80
	SECTION code_clib
	SECTION code_math
	SECTION code_string
	SECTION rodata_compiler
	SECTION rodata_clib
	SECTION data_compiler
	SECTION data_clib
	SECTION data_crt0
	SECTION data_end
	PUBLIC DATA_END_
DATA_END_:
	SECTION bss_page
	ORG 0x4800
	PUBLIC _buf,CLEAR_FROM,CLEAR_TO,QUEUE_
	defc CLEAR_FROM = 0x4800
	defc CLEAR_TO = 0x5F00
	defc QUEUE_ = 0x5800
_buf:	defs 512
	SECTION bss_compiler
	SECTION bss_crt0
	SECTION bss_clib
	SECTION bss_l_sccz80
	SECTION bss_l
