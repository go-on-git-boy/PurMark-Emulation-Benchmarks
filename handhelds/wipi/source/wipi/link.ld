ENTRY(start)
SECTIONS { . = 0x10000; .text : { *(.text.entry) *(.text*) *(.rodata*) } .data : ALIGN(8) { *(.data*) } .bss : ALIGN(8) { *(.bss*) *(COMMON) . = ALIGN(8); } /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
