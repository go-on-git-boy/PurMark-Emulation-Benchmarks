SECTIONS { . = 0x400000; .text : { *(.start) *(.text*) *(.rodata*) *(.data*) } . = 0x1100; .bss (NOLOAD) : { *(.bss*) *(COMMON) } }
