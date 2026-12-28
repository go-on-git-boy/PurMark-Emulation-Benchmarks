SECTIONS { . = 0x10000; .all : { *(.start) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); } bss_ = .; .bss (NOLOAD) : { *(.bss*) *(COMMON) . = ALIGN(8); . += 0x400; stack_fiq = .; . += 0x2000; stack_top = .; } bss_end = stack_top - 0x2400; /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }
ASSERT(bss_ < 0xA0000,"program and data too large: the disc's loader waits at 0xA0000")
ASSERT(stack_top < 0x100000,"too large: the music lies from 0x100000")
