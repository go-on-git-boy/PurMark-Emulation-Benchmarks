OUTPUT_FORMAT("elf32-m68k")
SECTIONS { . = 0; .text : { build/substart.o(.text) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); } .bss (NOLOAD) : { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _bss_end = .; }
 ASSERT(_bss_end < 0x20000,"the sounds lie from 0x20000 on")
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) } }
