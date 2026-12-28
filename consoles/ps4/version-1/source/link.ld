ENTRY(_start)
PHDRS { text PT_LOAD FLAGS(5); data PT_LOAD FLAGS(6); }
SECTIONS {
 . = 0x0;
 .text : { *(.text.start) *(.text .text.*) } :text
 .rodata : { *(.rodata .rodata.*) } :text
 .rela.dyn : { *(.rela.dyn) } :text
 . = ALIGN(0x4000);
 .data : { *(.data .data.*) *(.data.rel.ro .data.rel.ro.*) *(.got .got.plt) } :data
 .dynamic : { *(.dynamic) } :data
 .bss : { *(.bss .bss.*) *(COMMON) } :data
 /DISCARD/ : { *(.eh_frame*) *(.comment) *(.note*) *(.interp) *(.gnu.hash) *(.gnu.version*) }
}
