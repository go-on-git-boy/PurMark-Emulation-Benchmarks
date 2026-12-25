/* the commands of PIP2 take the room from 40 up to the values; those of RISC-V, which are only read by rv2pip.py, lie far away */
ENTRY(start)
SECTIONS { .text 0x10000000 : { *(.text.entry) *(.text*) } .data 40+0x18000 : { *(.data*) *(.rodata*) *(.sdata*) *(.srodata*) . = ALIGN(8); } .bss : { *(.sbss*) *(.bss*) *(COMMON) . = ALIGN(8); } /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) *(.riscv*) } }
