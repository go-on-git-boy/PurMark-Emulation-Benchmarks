OUTPUT_FORMAT("elf32-tradlittlemips") ENTRY(_start)
SECTIONS { . = 0x80010000; .text : { *(.text.start) *(.text*) *(.rodata*) *(.data*) *(.sdata*) . = ALIGN(4); } _bss = .; .bss : { *(.sbss*) *(.bss*) *(COMMON) . = ALIGN(4); } _end = .; /DISCARD/ : { *(.reginfo) *(.MIPS*) *(.comment) *(.pdr) *(.gnu*) *(.note*) *(.eh_frame*) } }
