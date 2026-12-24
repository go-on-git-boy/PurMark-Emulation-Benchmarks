OUTPUT_ARCH(arm)
ENTRY(_start)
SECTIONS {
	. = 0x0C000000;
	.text : { KEEP(*(.start)) *(.text* .glue*) *(.rodata*) . = ALIGN(4); }
	__textend = .;
	__datastart = .;
	.data : { *(.data*) . = ALIGN(4); }
	__bssstart = .;
	.bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(4); }
	__bssend = .;
	ASSERT(__bssend < 0x0C6F0000, "too large")
	__stack = 0x0C700000;
	/DISCARD/ : { *(.ARM.*) *(.comment) *(.eh_frame*) *(.init*) *(.fini*) }
}
