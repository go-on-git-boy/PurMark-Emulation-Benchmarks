ENTRY(_start)
MEMORY { z : ORIGIN = 0x02, LENGTH = 0xFE  ram : ORIGIN = 0x200, LENGTH = 0x1900  rom : ORIGIN = 0x8000, LENGTH = 0x7FB0 }
__rc0 = 0x02; INCLUDE imag-regs.ld
__stack = 0x1FFF;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .text : { KEEP(*(.start)) *(.text .text.*) } >rom
 .ram : { __ram_run = .; *(.ramcode) *(.rodata .rodata.*) *(.data .data.*) } >ram AT>rom
 __ram_load = LOADADDR(.ram); __ram_size = SIZEOF(.ram);
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
}
OUTPUT_FORMAT { TRIM(rom) }
