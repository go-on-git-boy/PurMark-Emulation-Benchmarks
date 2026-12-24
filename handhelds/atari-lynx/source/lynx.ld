ENTRY(_start)
MEMORY { z : ORIGIN = 0x20, LENGTH = 0xE0  ram : ORIGIN = 0x200, LENGTH = 0xBE00 }
__rc0 = 0; INCLUDE imag-regs.ld
__stack = 0xC000;
SECTIONS {
 .zp (NOLOAD) : { __zbss_start = .; *(.zp .zp.*) __zbss_size = . - __zbss_start; } >z
 .start : { KEEP(*(.start)) } >ram
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) } >ram
 .bss (NOLOAD) : { __bss_start = .; *(.bss .bss.* .noinit .noinit.* COMMON) font_ram = .; . = . + 1088; pool = .; } >ram
}
OUTPUT_FORMAT { TRIM(ram) }
