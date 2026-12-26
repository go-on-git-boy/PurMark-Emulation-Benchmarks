ENTRY(_start)
MEMORY { rom : ORIGIN = 0xE000, LENGTH = 0x1FF6  vec : ORIGIN = 0xFFF6, LENGTH = 10 }
SECTIONS { .text : { *(.text .text.*) } >rom  .vec : { KEEP(*(.vec)) } >vec }
OUTPUT_FORMAT { FULL(rom) FULL(vec) }
