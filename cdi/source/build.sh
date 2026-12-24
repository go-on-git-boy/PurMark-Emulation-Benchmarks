#!/bin/bash
# build.sh OUTFOLDER : makes cdimono1.zip (our own start program) and "CD-i Engine Benchmark.chd" (our own disc)
# needs on Ubuntu 24.04: apt install gcc-m68k-linux-gnu python3-numpy python3-pil
set -e; S="$(cd "$(dirname "$0")"; pwd)"; O="$(mkdir -p "$1"; cd "$1"; pwd)"; B="$(mktemp -d)"; trap 'rm -rf "$B"' EXIT; cd "$S"
python3 gen.py "$B"
F="-m68000 -O2 -ffreestanding -fno-builtin -nostdlib -fomit-frame-pointer -fno-toplevel-reorder -fno-delete-null-pointer-checks -Wall -Wno-unused -Wno-array-bounds -Wno-misleading-indentation -Wa,--noexecstack -I$B -Wa,-I$B"
for f in start.S main.c data.S; do m68k-linux-gnu-gcc $F -c $f -o "$B/${f%.*}.o"; done
m68k-linux-gnu-ld -z noexecstack -T link.ld "$B/start.o" "$B/main.o" "$B/data.o" -o "$B/bench.elf"; m68k-linux-gnu-objcopy -O binary "$B/bench.elf" "$B/bench.bin"
python3 disc.py "$B/bench.bin" "$O"; ls -l "$O"
