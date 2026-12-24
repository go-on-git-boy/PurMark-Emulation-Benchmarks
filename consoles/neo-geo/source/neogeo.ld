MEMORY { rom : ORIGIN = 0, LENGTH = 0x80000  ram : ORIGIN = 0x100000, LENGTH = 0xF000 }
SECTIONS { .text : { *(.text.start) *(.text*) *(.rodata*) . = ALIGN(4); _data_from = .; } >rom
 .data : { _data = .; *(.data*) . = ALIGN(4); _edata = .; } >ram AT>rom
 .bss (NOLOAD) : { _bss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } >ram
 /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
