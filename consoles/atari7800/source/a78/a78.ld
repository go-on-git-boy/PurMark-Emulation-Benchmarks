/* C000 to FFFF: the program. 1800: lists of figures (1984 bytes), 2200 on: memory of the program */
ENTRY(start)
MEMORY { z : ORIGIN = 0x40, LENGTH = 0xC0  ram : ORIGIN = 0x2200, LENGTH = 0x580  rom : ORIGIN = 0xC000, LENGTH = 0x3FF8  vec : ORIGIN = 0xFFF8, LENGTH = 8 }
__rc0 = 0x40; INCLUDE imag-regs.ld
__stack = 0x2800;
SECTIONS {
 .regs (NOLOAD) : { . += 32; } >z
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) __end = .; } >rom
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .vec : { KEEP(*(.vec)) } >vec
}
OUTPUT_FORMAT { FULL(rom) FULL(vec) }
