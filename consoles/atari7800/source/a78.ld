/* 4000 to 8FFF: the program, 9000 to FFF7: pictures and lists where the picture chip wants them. 1800 to 27FF: memory; 2200 on: lines of text, only on the pages */
ENTRY(start)
MEMORY { z : ORIGIN = 0x40, LENGTH = 0xC0  ram : ORIGIN = 0x2430, LENGTH = 0x350  rom : ORIGIN = 0x4000, LENGTH = 0x4FFE  emp : ORIGIN = 0x8FFE, LENGTH = 2  pics : ORIGIN = 0x9000, LENGTH = 0x6FF8  vec : ORIGIN = 0xFFF8, LENGTH = 8 }
__rc0 = 0x40; INCLUDE imag-regs.ld
__stack = 0x2800;
SECTIONS {
 .regs (NOLOAD) : { . += 32; } >z
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) __end = .; } >rom
 .empty : { KEEP(*(.empty)) } >emp
 .pics : { KEEP(*(.pics)) } >pics
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .vec : { KEEP(*(.vec)) } >vec
}
OUTPUT_FORMAT { FULL(rom) FULL(emp) FULL(pics) FULL(vec) }
