ENTRY(_start)
SECTIONS { . = 0x80000400; .text : { *(.text.start) *(.text*) *(.rodata*) } .data : { *(.data*) *(.sdata*) *(.lit*) } . = ALIGN(16); _bss = .; .bss : { *(.bss*) *(.sbss*) *(COMMON) } _end = ALIGN(16); /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.reginfo) *(.MIPS*) *(.gnu*) *(.pdr) } }
