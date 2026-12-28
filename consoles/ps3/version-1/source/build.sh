#!/bin/bash
# build.sh [flags] : makes "../PS3 Benchmark.elf".
# Needs gcc-powerpc64-linux-gnu (13.3), python3 and a compiler for the small processors in /opt/spu (spu-compiler.sh makes it).
# Flags for measuring: -DPART=0 to 3 repeats one scene without an end, -DDBG writes what happens to the console's text output.
set -e; cd "$(dirname "$0")"; W=$(mktemp -d); cp *.c *.h *.s *.ld *.py $W/; OUT=$PWD/..; cd $W; P=powerpc64-linux-gnu-; X=/opt/spu/bin/spu-elf-
python3 imports.py > imports.s; python3 progs.py > progs.h
${X}as spu.s -o s1.o; ${X}gcc -O2 -w -std=gnu11 -ffreestanding -fno-strict-aliasing -ffast-math -c spu.c -o s2.o; ${X}ld -T spu.ld s1.o s2.o -o spu.elf; python3 embed.py spu.elf > spu.h
${P}gcc -mcpu=cell -maltivec -mabi=elfv1 -mno-vsx -O2 -ffreestanding -fno-stack-protector -fno-pic -fno-pie -fno-asynchronous-unwind-tables -fno-math-errno -fno-strict-aliasing -w -std=gnu11 "$@" -c main.c -o m.o
${P}as -mcell -maltivec start.s -o s.o; ${P}as -mcell imports.s -o i.o; ${P}ld -m elf64ppc --no-toc-optimize -T ps3.ld -o m.elf s.o m.o i.o
python3 pack.py m.elf "$OUT/PS3 Benchmark.elf" >/dev/null; rm -rf $W; sha256sum "$OUT/PS3 Benchmark.elf"
