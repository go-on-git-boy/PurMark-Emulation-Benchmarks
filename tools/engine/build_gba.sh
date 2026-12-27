#!/bin/bash
# build_gba.sh OUT.gba : needs gcc-arm-none-eabi and python3. Runs in the folder that make.py wrote
set -e; T=$(mktemp -d); P=arm-none-eabi-; F="-mcpu=arm7tdmi -marm -O2 -ffreestanding -fno-strict-aliasing -fno-tree-loop-distribute-patterns -w"
${P}gcc $F $DEF '-DCONSOLE_C="console_gba.c"' -c show.c -o $T/show.o; ${P}gcc -mcpu=arm7tdmi -c start_gba.s -o $T/start.o
${P}gcc -nostdlib -mcpu=arm7tdmi -T link_gba.ld -Wl,--no-warn-rwx-segments $T/start.o $T/show.o -lgcc -o $T/game.elf; ${P}objcopy -O binary $T/game.elf $T/game.bin
python3 -I -c "
import sys
b=bytearray(open(sys.argv[1],'rb').read()); b[0xBD]=(-(sum(b[0xA0:0xBD])+0x19))&255; b+=bytes(-len(b)%0x10000); open(sys.argv[2],'wb').write(b); print('game',len(b)//1024,'KB')" $T/game.bin "$1"; rm -r $T
