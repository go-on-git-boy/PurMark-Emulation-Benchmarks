/* the program at 1 MB, its empty memory in the low 640 KB */
SECTIONS { . = 0x100000; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) . = ALIGN(4); }
  . = 0x10000; bss_from = .; .bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(4); } bss_to = .; ASSERT(bss_to < 0x9C000, "too much memory")
  /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) } }
