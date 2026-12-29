SECTIONS { . = 0x1000; .text : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(8); } _end_image = .; _image = _end_image - 0x1000;
 .bss 0x10000 (NOLOAD) : { __bss = .; *(.cdbuf) *(.bss*) *(COMMON) . = ALIGN(8); __bss_end = .; . += 8192; stack_top = .; } __bss_n = (__bss_end - __bss) / 4;
 ASSERT(_end_image < 0x10000, "program too large") ASSERT(stack_top < 0x1FF000, "too much memory") /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
