OUTPUT_FORMAT("elf32-m68k")
MEMORY { rom (rx) : ORIGIN = 0, LENGTH = 1535K
 ram (rwx) : ORIGIN = 0xFF0000, LENGTH = 62K }
SECTIONS {
 .text : { build/start.o(.start) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); } > rom
 .data : { *(.data .data.*) } > rom
 ASSERT(SIZEOF(.data)==0,"no starting values in RAM")
 .bss (NOLOAD) : { *(.bss .bss.* COMMON) } > ram
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
