SECTIONS { . = 0; .text : { *(.head) *(.text*) *(.rodata*) } .bss 0xF00000 : { *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
