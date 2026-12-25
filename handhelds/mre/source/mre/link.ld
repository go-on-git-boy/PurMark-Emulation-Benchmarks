ENTRY(start)
PHDRS { text PT_LOAD FLAGS(5); data PT_LOAD FLAGS(6); dynamic PT_DYNAMIC FLAGS(6); }
SECTIONS { . = 0x100; .hash : { *(.hash) } :text .dynsym : { *(.dynsym) } .dynstr : { *(.dynstr) } .rel.dyn : { *(.rel*) } .text : { *(.text*) *(.rodata*) } :text . = ALIGN(4096); .dynamic : { *(.dynamic) } :data :dynamic .got : { *(.got*) } :data .data : { *(.data*) } :data .bss : ALIGN(8) { *(.bss*) *(COMMON) } :data /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) *(.interp) } }
