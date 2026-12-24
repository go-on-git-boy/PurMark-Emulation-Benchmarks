ENTRY(_start)
SECTIONS {
	.boot 0xFFF00100 : { *(.boot) . = ALIGN(16); _load = .; }
	. = 0x4000; _text = .;
	.text : AT(_load) { *(.text*) *(.rodata*) *(.data*) *(.sdata*) . = ALIGN(16); _edata = .; }
	.bss (NOLOAD) : AT(0) { *(.bss*) *(.sbss*) *(COMMON) . = ALIGN(16); _end = .; }
	/DISCARD/ : { *(.comment) *(.note*) *(.gnu*) *(.eh_frame) }
}
