OUTPUT_ARCH(powerpc:common64)
ENTRY(entry)
SECTIONS {
 . = 0x10200;
 .text : { *(.start) *(.text .text.*) }
 .rodata : { . = ALIGN(16); *(.rodata .rodata.*) *(.nids) . = ALIGN(8); stubs_begin = .; *(.stubs) stubs_end = .; ents = .; *(.ents) ents_end = .; . = ALIGN(8); *(.entry) }
 .param1 : { *(.param1) }
 .param2 : { *(.param2) }
 text_end = .;
 . = 0x10000000;
 .data : { *(.data .data.*) *(.opd) . = ALIGN(8); *(.got .toc .got.*) *(.addrs) *(.branch_lt) . = ALIGN(16); }
 data_end = .;
 .bss : { *(.bss .bss.*) *(COMMON) }
 bss_end = .;
 /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.gnu*) }
}
