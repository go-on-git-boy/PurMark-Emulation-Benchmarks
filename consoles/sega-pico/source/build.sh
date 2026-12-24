#!/bin/bash
# build.sh OUT.bin [-DPART=n] : needs gcc-m68k-linux-gnu, python3, python3-pil
set -e; O=$(realpath -m "$1"); shift; cd "$(dirname "$0")"; mkdir -p build; P=m68k-linux-gnu-
python3 gen.py 2>/dev/null
F="-m68000 -O2 -ffreestanding -fno-pic -fno-strict-aliasing -fomit-frame-pointer -fno-tree-loop-distribute-patterns -fwrapv -Wall -Wno-parentheses -Wno-misleading-indentation -Wno-unused"
${P}gcc -m68000 -c start.s -o build/start.o; ${P}gcc -m68000 -c code.s -o build/code.o; ${P}gcc $F "$@" -c main.c -o build/main.o
${P}ld -T md.ld build/start.o build/code.o build/main.o -o build/game.elf; ${P}size build/game.elf | tail -1; ${P}objcopy -O binary build/game.elf build/game.bin
python3 -I -c "
import sys
b=bytearray(open('build/game.bin','rb').read()); assert len(b)<=1<<20; b+=bytes((1<<20)-len(b)); s=sum(b[i]<<8|b[i+1] for i in range(512,len(b),2))&65535; b[0x18E]=s>>8; b[0x18F]=s&255; open(sys.argv[1],'wb').write(b); print(len(b),'bytes')" "$O"
