ENTRY(_start)
SECTIONS { . = 0; .all : { KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(8); *(.bss .bss.* COMMON) . = ALIGN(8); }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.ARM.attributes) *(.init_array*) *(.fini_array*) } }
