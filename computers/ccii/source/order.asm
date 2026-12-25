; order.asm : where the parts of the program go
	SECTION code_start
	ORG 0x8200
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
	ORG 0xb800
	PUBLIC _buf,CLEAR_FROM,CLEAR_TO
	defc CLEAR_FROM = 0xb800
	defc CLEAR_TO = 0xbf80
_buf:	defs 256
	SECTION bss_compiler
	SECTION bss_crt0
	SECTION bss_clib
	SECTION bss_l_sccz80
	SECTION bss_l
