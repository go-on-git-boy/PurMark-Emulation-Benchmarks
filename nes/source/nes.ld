ENTRY(_start)
MEMORY { z : ORIGIN = 0x22, LENGTH = 0xDE  ram : ORIGIN = 0x200, LENGTH = 0x500  cart : ORIGIN = 0x6000, LENGTH = 0x2000  rom : ORIGIN = 0x8000, LENGTH = 0x7C00  high : ORIGIN = 0xFC00, LENGTH = 0x3FA  vec : ORIGIN = 0xFFFA, LENGTH = 6 }
__rc0 = 0x02; INCLUDE imag-regs.ld
__stack = 0x7FF;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .oam (NOLOAD) : { *(.oam) } >ram
 .fast (NOLOAD) : { *(.fast) } >ram
 .text : { *(.tables) *(.text .text.*) *(.rodata .rodata.*) } >rom AT>rom
 .ramcode : { __ram_run = .; *(.ramcode) } >cart AT>rom
 __ram_load = LOADADDR(.ramcode); __ram_size = SIZEOF(.ramcode); ASSERT(SIZEOF(.ramcode) < 256, "too long")
 .data : { *(.data .data.*) } >cart AT>rom
 ASSERT(SIZEOF(.data) == 0, "no data with values")
 .lines ALIGN(256) (NOLOAD) : { *(.lines) } >cart
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >cart
 .high : { KEEP(*(.drums)) KEEP(*(.start)) } >high AT>high
 .vec : { KEEP(*(.vec)) } >vec AT>vec
}
OUTPUT_FORMAT { FULL(rom) FULL(high) FULL(vec) }
