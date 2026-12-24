OUTPUT_ARCH(tms9900)
SECTIONS {
 . = 0x8000;
 .text : { *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.low) }
 __end = .;
 .pad 0xF020 (NOLOAD) : { *(.pad) *(.bss .bss.* COMMON) }
 __pad = .;
}
