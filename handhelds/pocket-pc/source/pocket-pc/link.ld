ENTRY(start)
MEMORY { ram : ORIGIN = 0x30001000, LENGTH = 8M }
SECTIONS { .text : { *(.text.entry) *(.text*) *(.rodata*) *(.data*) . = ALIGN(8); } > ram .bss (NOLOAD) : { bss_start = .; *(.bss*) *(COMMON) . = ALIGN(8); bss_end = .; . += 65536; stack_top = .; } > ram /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
