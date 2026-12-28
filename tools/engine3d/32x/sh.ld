/* the program and its memory in the 32X's fast memory, what gen.py made in the cartridge */
SECTIONS { . = 0x06000000; .text : { *(.head) *(.text*) *(.rodata*) *(.data*) . = ALIGN(16); } _bss_ = .; .bss : { *(.bss*) *(COMMON) . = ALIGN(4); } _bss_end = .; . = 0x02080000; .romdata : { *(.romdata) } /DISCARD/ : { *(.comment) *(.eh_frame*) } }

ASSERT(_bss_end < 0x0603D800,"program and memory too large for the 32X")
