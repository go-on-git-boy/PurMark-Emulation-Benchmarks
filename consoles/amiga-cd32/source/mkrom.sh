# makes o/kick40060.CD32: 1 MB, the second half is seen at F80000 and starts the machine, the first at E00000 is empty
set -e; mkdir -p o; G="m68k-linux-gnu-gcc -m68020 -mtune=68020 -msoft-float -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fomit-frame-pointer -Os -w"
$G -c rom0.s -o o/rom0.o; $G -c rom.c -o o/rom.o
cat > o/rom.ld <<'L'
SECTIONS { . = 0xF80000; .text : { o/rom0.o(.text) *(.text*) *(.rodata*) } . = 0x1F4000; .bss (NOLOAD) : { *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }
L
m68k-linux-gnu-ld -T o/rom.ld o/rom0.o o/rom.o $(m68k-linux-gnu-gcc -m68020 -print-libgcc-file-name) -o o/rom.elf; m68k-linux-gnu-objcopy -O binary -j .text o/rom.elf o/rom.bin
python3 -c "b=open('o/rom.bin','rb').read(); print('start program',len(b)); open('o/kick40060.CD32','wb').write(bytes(524288)+b.ljust(524272,b'\0')+bytes([0,24,0,25,0,26,0,27,0,28,0,29,0,30,0,31]))"
