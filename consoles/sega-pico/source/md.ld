OUTPUT_FORMAT("elf32-m68k")
_rom_end = 0x400000;
MEMORY { rom (rx) : ORIGIN = 0, LENGTH = 4M
 ram (rwx) : ORIGIN = 0xFFFF8000, LENGTH = 31K }
SECTIONS {
 .text : { build/start.o(.text) *(.text .text.*) *(.rodata .rodata.*) *(.data2) . = ALIGN(4); } > rom
 .data : { *(.data .data.*) } > rom
 ASSERT(SIZEOF(.data)==0,"no starting values in RAM")
 .bss (NOLOAD) : { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _bss_end = .; } > ram
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
