OUTPUT_FORMAT(elf32-i386)
SECTIONS { . = 0; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } . = ALIGN(16); __file = .; .bss (NOLOAD) : { __bss = .; *(.bss*) *(COMMON) . = ALIGN(4); __end = .; } /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) } }
