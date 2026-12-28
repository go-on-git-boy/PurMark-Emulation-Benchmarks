SECTIONS {
  . = 0x02000000;
  .text : { *(.head) *(.text*) *(.rodata*) . = ALIGN(4); }
  _size = . - 0x02000000;
  . = 0x200;
  .data : { *(.data*) }
  ASSERT(SIZEOF(.data) == 0, "no values at the start: nothing loads them")
  . = 0x200;
  .bss (NOLOAD) : { *(.bss*) *(COMMON) }
  ASSERT(. < 0x700, "too many variables")
  /DISCARD/ : { *(.ARM*) *(.comment*) *(.note*) }
}
