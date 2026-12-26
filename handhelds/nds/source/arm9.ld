ENTRY(_start)
SECTIONS {
 . = 0x2000000;
 .text : { *(.start) *(.text*) *(.rodata*) . = ALIGN(4); }
 .data : { *(.data*) . = ALIGN(4); __itcm_from = .; }
 .itcm 0x1FF8000 : AT(__itcm_from) { __itcm_start = .; *(.itcm*) . = ALIGN(4); __itcm_end = .; }
 .bss __itcm_from + SIZEOF(.itcm) (NOLOAD) : { . = ALIGN(32); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }
 .dtcm 0xB000000 (NOLOAD) : { *(.dtcm*) . = ALIGN(4); __dtcm_end = .; }
 ASSERT(__itcm_end <= 0x2000000, "too much fast code")
 ASSERT(__dtcm_end <= 0xB002400, "too much fast data")
 ASSERT(__bss_end <= 0x23F0000, "too large")
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment) *(.ARM.attributes) *(.note*) }
}
