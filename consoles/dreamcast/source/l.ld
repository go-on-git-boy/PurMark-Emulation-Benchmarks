ENTRY(_start)
SECTIONS { . = 0x8C010000; .text : { *(.text.start) *(.text*) *(.rodata*) } .data : { *(.data*) } .bss : { . = ALIGN(4); bss0 = .; *(.bss*) *(COMMON) . = ALIGN(4); bss1 = .; } /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu*) } }
