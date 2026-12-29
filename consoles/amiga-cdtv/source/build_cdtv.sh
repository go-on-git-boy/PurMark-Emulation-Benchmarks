#!/bin/bash
# build_cdtv.sh OUT.cue : needs gcc-m68k-linux-gnu, genisoimage and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); P=m68k-linux-gnu-; F="-m68000 -ffreestanding -fno-builtin -fno-strict-aliasing -fno-tree-loop-distribute-patterns -fno-store-merging -fomit-frame-pointer -w"
${P}gcc $F -O2 $DEF -DFAST_TILES -DFAST_MAP '-DCONSOLE_C="console_cdtv.c"' -c show.c -o $T/show.o; ${P}gcc $F -c start_cdtv.s -o $T/start.o; ${P}gcc $F -c unpack_cdtv.s -o $T/unpack.o
${P}ld -T link_cdtv.ld $T/start.o $T/show.o $T/unpack.o -o $T/g.elf 2>&1 | grep -v "GNU-stack\|NOTE\|RWX" || true; ${P}objcopy -O binary -j .text $T/g.elf $T/g.bin; [ -z "$KEEP" ] || cp $T/g.elf "$KEEP"
# the start ROM: 256 KB
${P}gcc $F -c rom0_cdtv.s -o $T/rom0.o; ${P}gcc $F -Os -c rom_cdtv.c -o $T/rom.o; ${P}ld -Ttext 0xFC0000 -e rom $T/rom0.o $T/rom.o -o $T/rom.elf 2>&1 | grep -v "GNU-stack\|NOTE\|RWX" || true; ${P}objcopy -O binary -j .text -j .rodata $T/rom.elf $T/rom.bin
python3 -I build_cdtv.py $T/g.bin $T/rom.bin film.bin "$1"; rm -r $T
