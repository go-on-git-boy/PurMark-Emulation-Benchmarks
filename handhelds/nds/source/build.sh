#!/bin/bash
# build.sh OUT.nds [-DPART=n, -DTIME] : Ubuntu 24.04 with g++-arm-none-eabi, gcc, ffmpeg, python3 with numpy, scipy, Pillow and fast_simplification. ART=folder keeps the pictures, models and sounds for the next build
set -e; H="$(cd "$(dirname "$0")"; pwd)"; OUT=$(realpath -m "${1:-DS Benchmark.nds}"); shift || true; B=$(mktemp -d); C=arm-none-eabi-; cd "$H"; A="${ART:-$B/art}"
[ -f "$A/assets.s" ] || { mkdir -p "$A"; gcc -O2 -w host/tex.c -o "$A/tex" -lm; "$A/tex" "$A"; python3 lod.py host/models.h "$A" "$A/models_ds.h" 2> "$A/log"; python3 pics.py "$A"; python3 music.py "$A" 32000 music.wav 1.0; }
F="-O2 -ffreestanding -fno-builtin -fno-tree-loop-distribute-patterns -fno-strict-aliasing -fwrapv -mthumb-interwork -Wall -Wno-unused -Wno-parentheses -Wno-misleading-indentation -I$A -I."
${C}g++ $F -std=gnu++17 -fno-exceptions -fno-rtti -fno-threadsafe-statics -march=armv5te -mtune=arm946e-s -marm "$@" -c main.cpp -o $B/m.o; ${C}gcc -march=armv5te -c start9.s -o $B/s.o; ${C}gcc -march=armv5te -c "$A/assets.s" -o $B/a.o
${C}gcc -nostdlib -march=armv5te -mthumb-interwork -T arm9.ld -Wl,--no-warn-rwx-segments $B/s.o $B/m.o $B/a.o -lgcc -o $B/9.elf; ${C}objcopy -O binary $B/9.elf $B/9.bin
${C}gcc $F -std=gnu11 -DLOUD=${LOUD:-118} -mcpu=arm7tdmi -mthumb -nostdlib -T arm7.ld -Wl,--no-warn-rwx-segments sound7.c -lgcc -o $B/7.elf; ${C}objcopy -O binary -R .bss $B/7.elf $B/7.bin
[ -n "$KEEP" ] && cp $B/9.elf $B/7.elf $KEEP/; python3 pack.py "$OUT" $B/9.bin $B/7.bin "PurMark Emulation Benchmarks"; rm -r $B
