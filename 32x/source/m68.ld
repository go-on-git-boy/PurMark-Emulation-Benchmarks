SECTIONS { . = 0x00880000; .text : { *(.text*) *(.rodata*) *(.data*) } . = 0xFF0100; .bss : { *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
