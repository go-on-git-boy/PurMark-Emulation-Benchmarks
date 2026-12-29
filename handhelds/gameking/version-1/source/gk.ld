ENTRY(_start)
MEMORY { z : ORIGIN = 0xA0, LENGTH = 0x60  ram : ORIGIN = 0x200, LENGTH = 0x1D00  p : ORIGIN = 0x4000, LENGTH = 0x3FE0  v : ORIGIN = 0x7FE0, LENGTH = 0x20  d : ORIGIN = 0x8000, LENGTH = 0x8000 }
__rc0 = 0x80; INCLUDE imag-regs.ld
__stack = 0x2000;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.*) *(.bss.bend .bss.ck1 .bss.ck2 .bss.pos .bss.pic .bss.rs) } >z
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON .data .data.*) } >ram
 .text : { KEEP(*(.start)) *(.text .text.*) } >p
 .vec : { KEEP(*(.vec)) } >v
 .far : { *(.far) } >d
 .rodata : { *(.rodata .rodata.*) } >d
}
OUTPUT_FORMAT { FULL(p) FULL(v) FULL(d) }
