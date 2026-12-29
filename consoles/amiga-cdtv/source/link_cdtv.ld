SECTIONS { . = 0x400; .text : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(8); } _end_image = .;
 .bss (NOLOAD) : { __bss = .; *(.bss*) *(COMMON) . = ALIGN(8); __bss_end = .; . += 3072; stack_top = .; } __bss_n = (__bss_end - __bss) / 4;
 ASSERT(stack_top <= 0xFF000, "too much memory") /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
