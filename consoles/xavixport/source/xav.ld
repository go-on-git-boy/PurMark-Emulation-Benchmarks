ENTRY(_start)
MEMORY { z : ORIGIN = 0x20, LENGTH = 0xDE  lo : ORIGIN = 0x200, LENGTH = 0x600  ram : ORIGIN = 0x2F00, LENGTH = 0xF00  rom : ORIGIN = 0x8000, LENGTH = 0x7F00  st : ORIGIN = 0xFF00, LENGTH = 0xFA  vec : ORIGIN = 0xFFFA, LENGTH = 6 }
__rc0 = 0; INCLUDE imag-regs.ld
__stack = 0x4000;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.* ) } >z
 .data : { *(.data .data.*) } >lo AT>rom
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .text : { *(.text .text.*) *(.rodata .rodata.*) } >rom AT>rom
 .start : { KEEP(*(.start)) } >st AT>st
 .vec : { KEEP(*(.vec)) } >vec AT>vec
 __data_load = LOADADDR(.data); __data_run = ADDR(.data); __data_size = SIZEOF(.data);
 ASSERT(__data_size <= 256, "too much to copy")
}
OUTPUT_FORMAT { FULL(rom) FULL(st) FULL(vec) }
