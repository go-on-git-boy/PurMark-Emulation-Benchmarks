OUTPUT_FORMAT("elf32-littlearm") ENTRY(_start)
MEMORY { rom : ORIGIN = 0x08000000, LENGTH = 32M  iw : ORIGIN = 0x03000000, LENGTH = 0x7C00 }
SECTIONS { .text : { KEEP(*(.head)) *(.text*) *(.rodata*) . = ALIGN(4); } >rom _iw_from = .;
 .iw : { _iw = .; *(.iwram*) *(.data*) . = ALIGN(4); _iw_end = .; } >iw AT>rom
 .bss (NOLOAD) : { _bss = .; *(.bss*) *(COMMON) . = ALIGN(4); _bss_end = .; } >iw
 /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }
