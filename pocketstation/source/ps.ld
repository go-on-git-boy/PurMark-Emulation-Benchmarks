SECTIONS {
  . = 0x02000000;
  .text : { *(.head) *(.text*) *(.rodata*) . = ALIGN(4); }
  _size = . - 0x02000000;
  . = 0x200;
  .bss (NOLOAD) : { *(.data*) *(.bss*) *(COMMON) }
  ASSERT(. < 0x700, "too many variables")
  /DISCARD/ : { *(.ARM*) *(.comment*) *(.note*) }
}
