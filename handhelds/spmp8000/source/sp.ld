ENTRY(_start)
SECTIONS { . = 0xA00000; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) . = ALIGN(4); } .bss (NOLOAD) : { . = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; } /DISCARD/ : { *(.ARM.*) *(.comment) } }
