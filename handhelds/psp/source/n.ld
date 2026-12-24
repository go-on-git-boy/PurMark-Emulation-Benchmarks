OUTPUT_FORMAT("elf32-tradlittlemips") OUTPUT_ARCH(mips) ENTRY(_start)
PHDRS { all PT_LOAD FLAGS(7); }
SECTIONS { . = 0x08804000; .text : { *(.text .text.*) } :all .sceStub : { *(.sceStub.*) } :all .lib.stub : { __lib_stub_top = .; *(.lib.stub) __lib_stub_bottom = .; } :all .rodata.sceModuleInfo : { *(.rodata.sceModuleInfo) } :all .rodata : { *(.rodata .rodata.*) } :all .data : { *(.data .data.*) *(.sdata*) _gp = .; } :all .bss : { *(.bss .bss.* .sbss* COMMON) } :all /DISCARD/ : { *(.reginfo .MIPS.abiflags .note* .comment .pdr .gnu.attributes .eh_frame) } }
