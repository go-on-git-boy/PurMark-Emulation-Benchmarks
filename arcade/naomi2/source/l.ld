ENTRY(_start)
SECTIONS { . = 0x8C021000; .text : { *(.text.start) *(.text*) *(.rodata*) } .data : { *(.data*) . = ALIGN(32); } __bss = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(4); } __end = .; /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu*) } }
