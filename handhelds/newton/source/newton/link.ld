ENTRY(start)
MEMORY { rom : ORIGIN = 0, LENGTH = 0x7f0000 ram : ORIGIN = 0x04000000, LENGTH = 4M }
SECTIONS { .text : { *(.text.entry) *(.text*) *(.rodata*) . = ALIGN(8); data_from = .; } > rom .data : { data_start = .; *(.data*) . = ALIGN(8); data_end = .; } > ram AT > rom .bss (NOLOAD) : { bss_start = .; *(.bss*) *(COMMON) . = ALIGN(8); bss_end = .; . += 65536; stack_top = .; } > ram /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
