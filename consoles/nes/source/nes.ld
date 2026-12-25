ENTRY(_start)
MEMORY { z : ORIGIN = 0x22, LENGTH = 0xDE  ram : ORIGIN = 0x200, LENGTH = 0x500  cart : ORIGIN = 0x6000, LENGTH = 0x2000
 rom : ORIGIN = 0x8000, LENGTH = 0x2000  high : ORIGIN = 0xE000, LENGTH = 0x1FFA  vec : ORIGIN = 0xFFFA, LENGTH = 6
 o0 : ORIGIN = 0x0A000, LENGTH = 0x2000  o1 : ORIGIN = 0x1A000, LENGTH = 0x2000  o2 : ORIGIN = 0x2A000, LENGTH = 0x2000  o3 : ORIGIN = 0x3A000, LENGTH = 0x2000  o4 : ORIGIN = 0x4A000, LENGTH = 0x2000 }
__rc0 = 0x02; INCLUDE imag-regs.ld
__stack = 0x7FF;
SECTIONS {
 .zp (NOLOAD) : { *(.zp .zp.* .zp.data* .zp.rodata* .zp.bss* .zp.noinit*) } >z
 .oam (NOLOAD) : { *(.oam) } >ram
 .fast (NOLOAD) : { *(.fast) } >ram
 .high : { *(.tables) *(.text.irq) KEEP(*(.start)) *(.high) } >high AT>high
 .ramcode : { __ram_run = .; *(.ramcode) } >cart AT>high
 __ram_load = LOADADDR(.ramcode); __ram_size = SIZEOF(.ramcode); ASSERT(SIZEOF(.ramcode) < 256, "too long")
 .data : { *(.data .data.*) } >cart AT>high
 ASSERT(SIZEOF(.data) == 0, "no data with values")
 .lines ALIGN(256) (NOLOAD) : { *(.lines) } >cart
 .bss (NOLOAD) : { *(.bss .bss.* .noinit .noinit.* COMMON) } >cart
 .text : { *(.text .text.*) *(.rodata .rodata.*) } >rom AT>rom
 .o0 : { *(.o0) *(.o0c) } >o0 AT>o0
 .o1 : { *(.o1) *(.o1c) } >o1 AT>o1
 .o2 : { *(.o2) *(.o2c) } >o2 AT>o2
 .o3 : { *(.o3) *(.o3c) } >o3 AT>o3
 .o4 : { *(.o4) *(.o4c) } >o4 AT>o4
 .vec : { KEEP(*(.vec)) } >vec AT>vec
}
OUTPUT_FORMAT { FULL(o0) FULL(o1) FULL(o2) FULL(o3) FULL(o4) FULL(rom) FULL(high) FULL(vec) }
