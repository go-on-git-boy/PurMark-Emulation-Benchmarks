OUTPUT_FORMAT("elf32-powerpc") ENTRY(_start)
SECTIONS { . = 0x82010000; .text : { *(.start) *(.text*) *(.imports) } . = ALIGN(0x10000); _data = .; .data : { *(.rodata*) *(.data*) *(.got*) *(.sdata*) } _edata = .; . = ALIGN(16); .bss : { *(.sbss*) *(.bss*) *(COMMON) } _end = .;
 .names 0xF0000000 : { *(.names) } /DISCARD/ : { *(.comment) *(.note*) *(.gnu*) *(.eh_frame*) *(.PPC*) } }
