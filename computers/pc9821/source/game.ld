/* the program at 1 MB, its empty memory behind it */
SECTIONS { . = 0x100000; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) . = ALIGN(4); } game_end = .;
  bss_from = .; .bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(4); } bss_to = .; ASSERT(bss_to < 0x3F0000, "too much memory")
  /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) } }
