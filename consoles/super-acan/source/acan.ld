SECTIONS { . = 0; .text : { *(.text.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } . = 0xFC0000; _bss = .; .bss (NOLOAD) : { *(.bss*) *(COMMON) } . = ALIGN(4); _ebss = .; }
