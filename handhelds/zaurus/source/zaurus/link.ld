ENTRY(start)
MEMORY { rom : ORIGIN = 0, LENGTH = 0x11b6b0 ram : ORIGIN = 0xa0000000, LENGTH = 8M }
SECTIONS { .text : { *(.text.entry) *(.text*) *(.rodata*) . = ALIGN(8); data_from = .; } > rom .data : { data_start = .; *(.data*) . = ALIGN(8); data_end = .; } > ram AT > rom .bss (NOLOAD) : { bss_start = .; *(.bss*) *(COMMON) . = ALIGN(8); bss_end = .; . += 65536; stack_top = .; } > ram /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
