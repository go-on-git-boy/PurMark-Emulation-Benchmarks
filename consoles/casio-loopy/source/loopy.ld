OUTPUT_FORMAT("elf32-sh")
MEMORY { rom : ORIGIN = 0x0E000000, LENGTH = 0x400000  ram : ORIGIN = 0x09000000, LENGTH = 0x7E000  fast : ORIGIN = 0x0F000000, LENGTH = 0x400 }
SECTIONS {
 .text : { *(.text.start) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); } >rom
 .fast : { __fast = .; *(.fast .fast.*) . = ALIGN(4); __efast = .; } >fast AT>rom
 _fast_from = LOADADDR(.fast);
 .data : { *(.data .data.*) . = ALIGN(4); } >rom
 .bss (NOLOAD) : { _bss = .; *(.bss .bss.* COMMON) . = ALIGN(4); _ebss = .; } >ram
}
