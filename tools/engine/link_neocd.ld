OUTPUT_FORMAT("elf32-m68k")
SECTIONS { . = 0; .text : { *(.text.start) *(.text*) *(.rodata*) *(.data*) } . = ALIGN(4); .bss : { _bss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
ASSERT(_ebss < 0x100000, "program too large")
