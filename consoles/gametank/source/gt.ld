/* 8000 to FFFF: the program, 0200 to 1DFF: memory. The sound program runs in the sound chip's own memory */
ENTRY(start)
MEMORY { z : ORIGIN = 0x02, LENGTH = 0xFE  ram : ORIGIN = 0x202, LENGTH = 0x1C00  rom : ORIGIN = 0x8000, LENGTH = 0x7FFA  snd : ORIGIN = 0x200, LENGTH = 0x100  vec : ORIGIN = 0xFFFA, LENGTH = 6 }
__rc0 = 0x02; INCLUDE imag-regs.ld
__stack = 0x2000;
SECTIONS {
 .regs (NOLOAD) : { . += 32; } >z
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .text : { *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) __end = .; } >rom
 .acp : { KEEP(*(.acp)) } >snd AT>rom
 __ACP_LOAD__ = LOADADDR(.acp);
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >ram
 .vec : { KEEP(*(.vec)) } >vec
}
OUTPUT_FORMAT { FULL(rom) FULL(vec) }
