#!/bin/bash
# build.sh OUT : needs gcc-m68k-linux-gnu and python3; works in a new directory under /tmp
set -e
D=$(cd "$(dirname "$0")"; pwd); O=$(realpath -m "$1"); W=$(mktemp -d); X=m68k-linux-gnu-; F="-m68000 -O2 -ffreestanding -fno-pic -fomit-frame-pointer"
python3 "$D/ti.py" ti89 "$W/g.c" FF0A1325; cp "$D/main89.c" "$D/ti89.ld" "$W/"; cd "$W"
(echo "typedef unsigned char u8;"; grep -v "pragma\|typedef" glow.c | sed 's/^const u8 LAND/const __attribute__((aligned(4))) u8 LAND/') > low.c
${X}gcc $F -c main89.c -o main.o; ${X}gcc $F -c low.c; ${X}ld -T ti89.ld -o g.elf main.o low.o; ${X}objcopy -O binary -j .text g.elf g.bin
python3 "$D/mk.py" g.bin $(${X}nm g.elf | awk '$3=="start"{print $1}') ti89.zip; cp ti89.zip "$O"
