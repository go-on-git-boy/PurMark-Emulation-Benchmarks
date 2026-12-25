ENTRY(start)
SECTIONS { . = 0x10000000; .text : { *(.text.entry) *(.text*) *(.rodata*) } .data : ALIGN(8) { *(.data*) } . = ALIGN(8); bss_start = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(8); } bss_end = .; . += 65536; stack_top = .; /DISCARD/ : { *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) } }
