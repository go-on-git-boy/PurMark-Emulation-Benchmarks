ENTRY(_start)
SECTIONS { . = 0x3800000; .text : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } .bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(4); __end = .; } ASSERT(__end < 0x380F000, "sound program too large") /DISCARD/ : { *(.ARM.exidx*) *(.comment) *(.ARM.attributes) } }
