OUTPUT_FORMAT("elf32-v810") ENTRY(_start)
MEMORY { rom : ORIGIN = 0xFFFC0000, LENGTH = 0x3FE00  vec : ORIGIN = 0xFFFFFE00, LENGTH = 0x200  ram : ORIGIN = 0x05000000, LENGTH = 0xF000 }
SECTIONS { .text : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) } >rom  .vec : { *(.vec) } >vec
 .data : { *(.data .data.* .sdata .sdata.* .zdata) } >ram  .bss (NOLOAD) : { *(.bss .bss.* .sbss .sbss.* .zbss COMMON) } >ram  __gp = 0x05008000; }
ASSERT(SIZEOF(.data)==0,"nothing may need a start value in memory")
