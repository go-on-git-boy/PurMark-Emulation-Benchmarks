ENTRY(_start)
SECTIONS { . = 0x200000; .text : { *(.start) *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) *(.sdata*) . = ALIGN(16); }
  bss_from = .; .bss : { *(.sbss*) *(.bss*) *(COMMON) . = ALIGN(16); } bss_to = .; ASSERT(bss_to < 0x800000, "too much memory")
  /DISCARD/ : { *(.note*) *(.comment*) *(.eh_frame*) *(.gnu.attributes) } }
