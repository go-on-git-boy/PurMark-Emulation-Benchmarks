ENTRY(_start)
MEMORY { z : ORIGIN = 0x10, LENGTH = 0xD0  r : ORIGIN = 0x200, LENGTH = 0xC00 }
__rc0 = 0x10; INCLUDE imag-regs.ld
SECTIONS { .zp : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss*) } >z .text : { _start = .; KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) } >r .bss : { *(.bss .bss.* .noinit .noinit.*) } >r }
OUTPUT_FORMAT { TRIM(r) }
