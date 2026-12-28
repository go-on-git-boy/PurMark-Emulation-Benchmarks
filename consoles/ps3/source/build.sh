#!/bin/bash
# build.sh OUT [-D..] : builds the PlayStation 3 Benchmark from the files here into OUT (an .elf).
# Needs gcc-powerpc64-linux-gnu (13.3, Ubuntu 24.04) and python3. Nothing of Sony's is used.
# -DPART=0 to 3 repeats one scene without an end, for measuring.
set -e; cd "$(dirname "$0")"; O=$(realpath -m "$1"); shift; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; P=powerpc64-linux-gnu-
python3 imports.py > "$W/imports.s"; python3 progs.py > "$W/progs.h"
${P}gcc -mcpu=cell -maltivec -mabi=elfv1 -mno-vsx -O2 -ffp-contract=off -ffreestanding -fno-stack-protector -fno-pic -fno-pie -fno-asynchronous-unwind-tables -fno-math-errno -fno-strict-aliasing -fwrapv -fsigned-char -w -std=gnu11 -I"$W" -I. "$@" -c main.c -o "$W/m.o"
${P}as -mcell -maltivec start.s -o "$W/s.o"; ${P}as -mcell "$W/imports.s" -o "$W/i.o"; ${P}ld -m elf64ppc --no-toc-optimize -T ps3.ld -o "$W/m.elf" "$W/s.o" "$W/m.o" "$W/i.o"
python3 pack.py "$W/m.elf" "$O" >/dev/null
