ENTRY(_start)
MEMORY { ram : ORIGIN = 0x2800, LENGTH = 0x800 }
SECTIONS { .text : { *(.text .text.*) } >ram }
OUTPUT_FORMAT { FULL(ram) }
