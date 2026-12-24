SECTIONS { . = 0x81200000; .all : { *(.text.start) *(.text*) *(.rodata*) *(.data*) *(.bss*) *(COMMON) . = ALIGN(32); LONG(0) } /DISCARD/ : { *(.comment) *(.gnu*) *(.eh_frame*) } }
