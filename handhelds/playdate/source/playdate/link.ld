ENTRY(entry)
SECTIONS { . = 0; .text : { *(.text.entry) *(.text*) *(.rodata*) } .data : ALIGN(8) { *(.data*) } .bss : ALIGN(8) { *(.bss*) *(COMMON) } /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
