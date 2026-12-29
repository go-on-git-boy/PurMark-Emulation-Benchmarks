#!/bin/bash
# build_cd32.sh OUT.cue : needs gcc-m68k-linux-gnu, genisoimage and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); P=m68k-linux-gnu-; F="-m68020 -mtune=68020 -msoft-float -ffreestanding -fno-builtin -fno-strict-aliasing -fno-tree-loop-distribute-patterns -fomit-frame-pointer -w"; L=$(${P}gcc -m68020 -print-libgcc-file-name)
${P}gcc $F -O2 $DEF -DFAST_TILES -DFAST_MAP '-DCONSOLE_C="console_cd32.c"' -c show.c -o $T/show.o; ${P}gcc $F -c start_cd32.s -o $T/start.o
${P}ld -T link_cd32.ld $T/start.o $T/show.o $L -o $T/g.elf 2>&1 | grep -v "GNU-stack\|NOTE\|RWX" || true; ${P}objcopy -O binary -j .text $T/g.elf $T/g.bin
# the start ROM: 1 MB, the second half is seen at F80000 and starts the machine
${P}gcc $F -c rom0_cd32.s -o $T/rom0.o; ${P}gcc $F -Os -c rom_cd32.c -o $T/rom.o
echo "SECTIONS { . = 0xF80000; .text : { $T/rom0.o(.text) *(.text*) *(.rodata*) } . = 0x1F4000; .bss (NOLOAD) : { *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) } }" > $T/rom.ld
${P}ld -T $T/rom.ld $T/rom0.o $T/rom.o $L -o $T/rom.elf 2>&1 | grep -v "GNU-stack\|NOTE\|RWX" || true; ${P}objcopy -O binary -j .text $T/rom.elf $T/rom.bin
python3 -I build_cd32.py $T/g.bin $T/rom.bin film.bin "$1"; rm -r $T
