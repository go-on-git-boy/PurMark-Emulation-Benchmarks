OUTPUT_FORMAT("elf32-sh")
MEMORY { rom : ORIGIN = 0x0E000000, LENGTH = 0x400000  ram : ORIGIN = 0x09000000, LENGTH = 0x70000 }
SECTIONS {
 .text : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); } >rom
 .bss (NOLOAD) : { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _ebss = .; } >ram
}
