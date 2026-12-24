/* 18 KB cartridge in the order 8000, A000, 4000. The four bytes at 8000 are how emulators tell this order from others */
ENTRY(start)
MEMORY { z : ORIGIN = 0x10, LENGTH = 0xF0  ram : ORIGIN = 0x200, LENGTH = 0x200  rom : ORIGIN = 0x8000, LENGTH = 0x3FE8  set : ORIGIN = 0xBFE8, LENGTH = 0x18  low : ORIGIN = 0x4000, LENGTH = 0x800 }
__rc0 = 0x10; INCLUDE imag-regs.ld
__stack = 0x170;
SECTIONS {
 .regs (NOLOAD) : { . += 32; } >z
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .low : { *(.low) } >low
 .order : { KEEP(*(.order)) } >rom
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) __end = .; } >rom
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .setup : { KEEP(*(.setup)) } >set
}
OUTPUT_FORMAT { FULL(rom) FULL(set) FULL(low) }
