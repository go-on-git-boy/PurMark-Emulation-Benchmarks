SECTIONS {
 . = 0x800000; .head : { *(.head) }
 .text : { *(.text*) } .rodata : { *(.rodata*) } .assets : { *(.assets) } _end = .;
 .data 0x8000 : { *(.data*) *(.got*) } ASSERT(SIZEOF(.data)==0,"no start values in RAM")
 .bss 0x8000 (NOLOAD) : { __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; } ASSERT(__bss_end<0x100000,"RAM full")
 /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) }
}
