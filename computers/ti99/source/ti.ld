OUTPUT_ARCH(tms9900)
SECTIONS {
 . = 0xA000;
 .text : { *(.start) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.low) }
 __end = .;
 .pad 0x8320 (NOLOAD) : { *(.pad) }
 __pad = .;
 .bss 0x2000 (NOLOAD) : { *(.bss .bss.* COMMON) }
 __bss = .;
}
rh = rb; rt = rb + 32;
