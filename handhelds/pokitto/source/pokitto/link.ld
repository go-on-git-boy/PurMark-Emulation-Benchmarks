ENTRY(main)
MEMORY { rom (rx) : ORIGIN = 0, LENGTH = 256K  ram (rwx) : ORIGIN = 0x10000000, LENGTH = 32K }
SECTIONS { .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) . = ALIGN(4); } > rom  data_from = LOADADDR(.data); .data : { data_start = .; *(.data*) . = ALIGN(4); data_end = .; } > ram AT > rom  .bss (NOLOAD) : { bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); bss_end = .; } > ram  stack_top = 0x10008000; /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
