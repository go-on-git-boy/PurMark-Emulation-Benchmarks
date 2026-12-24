ENTRY(start)
SECTIONS { . = 0; .text : { *(.text.entry) *(.text*) *(.rodata*) } .data : ALIGN(8) { *(.got*) got_end = .; *(.data*) } .bss : ALIGN(8) { *(.bss*) *(COMMON) . = ALIGN(8); } list_at = .; /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
