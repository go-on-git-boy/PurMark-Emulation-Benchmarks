#!/bin/bash
# build.sh OUT.nds [-DPART=n, -DTIME] : Ubuntu 24.04 with gcc-arm-none-eabi and python3
set -e; H="$(cd "$(dirname "$0")"; pwd)"; OUT=$(realpath -m "${1:-DS Benchmark.nds}"); shift || true; B=$(mktemp -d); C=arm-none-eabi-; cd "$H"; X=; [ -f expect.h ] && X="-include expect.h"
F="-O3 -ffreestanding -fno-builtin -fno-ivopts -fno-tree-loop-distribute-patterns -fno-strict-aliasing -mthumb-interwork -Wall -Wno-unused -Wno-misleading-indentation"
${C}gcc $F -mthumb -march=armv5te -mtune=arm946e-s -marm $X "$@" -c main.c -o $B/m.o; ${C}gcc -march=armv5te -c start9.s -o $B/s.o
${C}gcc -nostdlib -march=armv5te -mthumb-interwork -T arm9.ld -Wl,--no-warn-rwx-segments $B/s.o $B/m.o -lgcc -o $B/9.elf; ${C}objcopy -O binary $B/9.elf $B/9.bin
${C}gcc $F -mcpu=arm7tdmi -mthumb -nostdlib -T arm7.ld -Wl,--no-warn-rwx-segments sound7.c -lgcc -o $B/7.elf; ${C}objcopy -O binary -R .bss $B/7.elf $B/7.bin
[ -n "$KEEP" ] && cp $B/9.elf $B/7.elf $KEEP/; python3 pack.py "$OUT" $B/9.bin $B/7.bin "${NAME:-DS Benchmark}"; rm -r $B
