ENTRY(begin) SECTIONS { . = 0x100; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } . = ALIGN(128); fill = .; .bss : { *(.bss*) *(COMMON) } . = ALIGN(128); last = .; }
