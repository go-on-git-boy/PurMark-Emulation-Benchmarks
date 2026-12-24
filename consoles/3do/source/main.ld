SECTIONS { . = 0x10000; .all : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } bss_ = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(8); . += 0x400; stack_fiq = .; . += 0x2000; stack_top = .; } bss_end = 0x10000 + SIZEOF(.all) + SIZEOF(.bss) - 0x2400; /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }
ASSERT(stack_top < 0x150000,"too large")
