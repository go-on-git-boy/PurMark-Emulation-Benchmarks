ENTRY(main)
MEMORY { rom (rx) : ORIGIN = 0x08000000, LENGTH = 512K  ram (rwx) : ORIGIN = 0x20000000, LENGTH = 128K }
SECTIONS { .text : { KEEP(*(.vectors)) *(.text*) *(.rodata*) . = ALIGN(4); } > rom  data_from = LOADADDR(.data); .data : { data_start = .; *(.data*) . = ALIGN(4); data_end = .; } > ram AT > rom  .bss (NOLOAD) : { bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); bss_end = .; } > ram  stack_top = 0x20020000; /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
