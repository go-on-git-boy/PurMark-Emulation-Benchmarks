OUTPUT_FORMAT("elf32-v810")
ENTRY(_start)
MEMORY { rom : ORIGIN = 0x07000000, LENGTH = 0xFFFDE0  vec : ORIGIN = 0xFFFFFE00, LENGTH = 0x200  ram : ORIGIN = 0x05000000, LENGTH = 0xF000 }
SECTIONS {
 .text : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); } >rom
 .data : { __data_start = .; *(.data .data.* .sdata .sdata.* .zdata) . = ALIGN(4); __data_end = .; } >ram AT>rom
 __data_load = LOADADDR(.data);
 .bss (NOLOAD) : { *(.bss .bss.* .sbss .sbss.* .zbss COMMON) } >ram
 .vec : { *(.vec) } >vec
 __gp = 0x05008000;
}
