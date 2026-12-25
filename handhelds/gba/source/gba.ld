OUTPUT_FORMAT("elf32-littlearm") ENTRY(_start)
MEMORY { rom : ORIGIN = 0x08000000, LENGTH = 32M  iw : ORIGIN = 0x03000000, LENGTH = 0x7C00  ew : ORIGIN = 0x02000000, LENGTH = 256K }
SECTIONS { .text : { KEEP(*(.head)) *(.text*) *(.rodata*) . = ALIGN(4); } >rom _iw_from = .;
 .iw : { _iw = .; *(.iwram*) *(.data*) . = ALIGN(4); _iw_end = .; } >iw AT>rom
 .bss (NOLOAD) : { _bss = .; *(.bss*) *(COMMON) . = ALIGN(4); _bss_end = .; } >iw
 /* the parts of the four scenes, all in the same place; main.c copies one when its scene starts */
 OVERLAY : NOCROSSREFS { .ov0 { *(.ov0*) } .ov1 { *(.ov1*) } .ov2 { *(.ov2*) } .ov3 { *(.ov3*) } } >iw AT>rom
 _ov = ADDR(.ov0); _ov0_from = LOADADDR(.ov0); _ov1_from = LOADADDR(.ov1); _ov2_from = LOADADDR(.ov2); _ov3_from = LOADADDR(.ov3); _ov0_n = SIZEOF(.ov0)+3&~3; _ov1_n = SIZEOF(.ov1)+3&~3; _ov2_n = SIZEOF(.ov2)+3&~3; _ov3_n = SIZEOF(.ov3)+3&~3;
 .ob0 (ADDR(.ov0)+SIZEOF(.ov0)+3&~3) (NOLOAD) : { *(.ovb0) _e0 = .; } .ob1 (ADDR(.ov0)+SIZEOF(.ov1)+3&~3) (NOLOAD) : { *(.ovb1) _e1 = .; } .ob2 (ADDR(.ov0)+SIZEOF(.ov2)+3&~3) (NOLOAD) : { *(.ovb2) _e2 = .; } .ob3 (ADDR(.ov0)+SIZEOF(.ov3)+3&~3) (NOLOAD) : { *(.ovb3) _e3 = .; }
 ASSERT(_e0<=0x03005400&&_e1<=0x03005400&&_e2<=0x03005400&&_e3<=0x03007C00,"fast memory full")
 .ebss (NOLOAD) : { _ebss = .; *(.ewram*) . = ALIGN(4); _ebss_end = .; } >ew
 /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }
