ENTRY(_start)
SECTIONS { . = 0x3800000; .text : { *(.start) *(.text*) *(.rodata*) *(.data*) *(.bss*) *(COMMON) . = ALIGN(4); } /DISCARD/ : { *(.ARM.exidx*) *(.comment) *(.ARM.attributes) } }
