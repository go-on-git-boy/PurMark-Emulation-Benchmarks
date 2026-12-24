ENTRY(_start)
MEMORY { z : ORIGIN = 0x20, LENGTH = 0xE0  ram : ORIGIN = 0x13C, LENGTH = 0x27C  rom : ORIGIN = 0x6000, LENGTH = 0x4000  far : ORIGIN = 0xA000, LENGTH = 0x4000 }
__rc0 = 0; INCLUDE imag-regs.ld
__stack = 0x3E0;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.*) *(.bss.fps .bss.low .bss.nb .bss.ck1 .bss.ck2 .bss.pos .bss.pic .bss.rs) } >z
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON .data .data.*) } >ram
 .text : { KEEP(*(.head)) KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) } >rom
 .far : { *(.far .farc) } >far
}
OUTPUT_FORMAT { FULL(rom) FULL(far) }
