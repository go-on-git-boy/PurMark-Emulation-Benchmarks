; order.asm : where the parts of the program go
	SECTION code_start
	ORG 0x0100
	SECTION tables_page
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
	ORG 0x6000
	PUBLIC _buf,WIDE,CLEAR_FROM,CLEAR_TO
	defc CLEAR_FROM = 0x6000
	defc CLEAR_TO = 0x7000
WIDE:	defs 1024
_buf:	defs 1024
	SECTION bss_compiler
	SECTION bss_crt0
	SECTION bss_clib
	SECTION bss_l_sccz80
	SECTION bss_l
