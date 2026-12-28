/* 4000 to BFFF: the program. 0400: list of lines, 0800 to 3FFF: figures, letters, pictures */
ENTRY(start)
MEMORY { z : ORIGIN = 0x80, LENGTH = 0x80  ram : ORIGIN = 0x500, LENGTH = 0x300  more : ORIGIN = 0x300, LENGTH = 0x100  spare : ORIGIN = 0x800, LENGTH = 0x80  rom : ORIGIN = 0x4000, LENGTH = 0x7FE8  vec : ORIGIN = 0xBFE8, LENGTH = 0x18 }
__rc0 = 0x80; INCLUDE imag-regs.ld
__stack = 0xB00;
SECTIONS {
 .regs (NOLOAD) : { . += 32; } >z
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) __end = .; } >rom
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .more (NOLOAD) : { *(.more) } >more
 .spare (NOLOAD) : { *(.spare) } >spare
 .vec : { KEEP(*(.vec)) } >vec
}
OUTPUT_FORMAT { FULL(rom) FULL(vec) }
