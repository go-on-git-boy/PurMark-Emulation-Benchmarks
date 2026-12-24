ENTRY(begin)
MEMORY { pics : ORIGIN = 0xFFC00000, LENGTH = 3M rom : ORIGIN = 0xFFF00000, LENGTH = 1M ram : ORIGIN = 0x00010000, LENGTH = 3M }
SECTIONS { .pics : { *(.pics) } > pics
 .vec : { *(.vec) } > rom
 .text : { *(.text*) *(.rodata*) . = ALIGN(4); __data_rom = .; } > rom
 .data : AT(__data_rom) { __data_start = .; *(.data*) *(.sdata*) . = ALIGN(4); __data_end = .; } > ram
 .bss (NOLOAD) : { *(.sbss*) *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; } > ram
 /DISCARD/ : { *(.comment) *(.gnu.attributes) *(.eh_frame*) *(.note*) } }
