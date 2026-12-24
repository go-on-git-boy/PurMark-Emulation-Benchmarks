ENTRY(_start)
MEMORY { z : ORIGIN = 0x20, LENGTH = 0xE0  ram : ORIGIN = 0x1740, LENGTH = 0x840  far : ORIGIN = 0x9000, LENGTH = 0x3000  rom : ORIGIN = 0xC000, LENGTH = 0x3FFA  vec : ORIGIN = 0xFFFA, LENGTH = 6 }
__rc0 = 0; INCLUDE imag-regs.ld
__stack = 0x2000;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.*) } >z
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON .data .data.*) } >ram
 .far : { *(.far) } >far
 .text : { KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) } >rom
 .vec : { KEEP(*(.vec)) } >vec
}
OUTPUT_FORMAT { FULL(far) FULL(rom) FULL(vec) }
