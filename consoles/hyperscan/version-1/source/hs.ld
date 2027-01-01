ENTRY(_start)
SECTIONS {
 . = 0xA00901FC;
 .vectors : { *(.vectors) . = 0xE04; *(.start) *(.text*) }
 .rodata : { *(.rodata*) . = ALIGN(4); }
 .data : { *(.data*) *(.sdata*) . = ALIGN(4); }
 _gp = .;
 .bss (NOLOAD) : { . = ALIGN(4); __bss_start = .; *(.sbss*) *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; . = ALIGN(16); . += 0x10000; stack_top = .; }
 /DISCARD/ : { *(.pdr) *(.comment) *(.reginfo) }
}
