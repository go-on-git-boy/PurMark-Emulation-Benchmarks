OUTPUT_FORMAT("elf32-v810","elf32-v810","elf32-v810")
OUTPUT_ARCH(v810)
ENTRY(_start)
SECTIONS
{
  . = 0x8000;
  .text : { *start.o(.text) *(.text .text.*) }
  .rodata ALIGN(16) : { *(.rodata .rodata.*) }
  .data ALIGN(16) : { *(.data .data.* .sdata .sdata.*) }
  __edata = ALIGN(4);
  .bss __edata (NOLOAD) : { *(.bss .bss.* .sbss .sbss.* COMMON) }
  __end = ALIGN(4);
  __gp = 0x8000;
  /DISCARD/ : { *(.comment) *(.note*) }
}
ASSERT(__end < 0x1FE000, "main memory is full")
