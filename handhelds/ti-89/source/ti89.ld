SECTIONS { . = 0x212100; .text : { *(.text*) *(.rodata*) } . = 0x7000; .bss (NOLOAD) : { *(.bss*) *(COMMON) *(.data*) _bss_end = ALIGN(4); } /DISCARD/ : { *(.eh_frame*) *(.comment) *(.note*) } }
