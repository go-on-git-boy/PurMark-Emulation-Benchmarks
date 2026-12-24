ENTRY(_start)
SECTIONS {
	.boot 0xBFC00000 : { *(.boot) . = ALIGN(16); _load = .; }
	. = 0x80001000; _text = .;
	.text : AT(_load) { *(.text*) *(.rodata*) *(.data*) *(.sdata*) *(.lit*) . = ALIGN(16); _edata = .; }
	.bss (NOLOAD) : { *(.bss*) *(.sbss*) *(COMMON) . = ALIGN(16); _end = .; }
	/DISCARD/ : { *(.reginfo) *(.MIPS*) *(.pdr) *(.comment) *(.note*) *(.gnu*) *(.eh_frame) }
}
