ENTRY(_start)
MEMORY { z : ORIGIN = 0x2020, LENGTH = 0xE0  ram : ORIGIN = 0x2200, LENGTH = 0x1C00  rom : ORIGIN = 0x8000, LENGTH = 0x7E00  st : ORIGIN = 0xFE00, LENGTH = 0x1F6  vec : ORIGIN = 0xFFF6, LENGTH = 10 }
__rc0 = 0x2000; INCLUDE imag-regs.ld
__stack = 0x3F00; /* a page is left free above: an interrupt can come while the pointer is half changed */
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.* ) } >z
 .lines ALIGN(512) (NOLOAD) : { *(.lines) } >ram
 .data : { *(.data .data.*) } >ram AT>rom
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .text : { *(.text .text.*) *(.rodata .rodata.*) } >rom AT>rom
 .start : { KEEP(*(.start)) } >st AT>st
 .vec : { KEEP(*(.vec)) } >vec AT>vec
 __data_load = LOADADDR(.data); __data_run = ADDR(.data); __data_size = SIZEOF(.data);
}
OUTPUT_FORMAT { FULL(rom) FULL(st) FULL(vec) }
