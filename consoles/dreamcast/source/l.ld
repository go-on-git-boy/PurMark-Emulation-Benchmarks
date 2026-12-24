ENTRY(_start)
SECTIONS { . = 0x8C010000; .text : { *(.text.start) *(.text*) *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu*) } }
