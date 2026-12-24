#!/bin/bash
# build.sh OUTDIR [-DPART=n] : needs v810-gcc (4.9.4 with John Brandwood's patches) in the PATH, python3, numpy, Pillow
set -e
cd "$(dirname "$0")"; O=${1:-..}; shift || true; mkdir -p "$O"; O=$(cd "$O"; pwd); T=$(mktemp -d); cp ./* "$T"/; cd "$T"
python3 gen.py . > gen.txt; tail -1 gen.txt
v810-gcc -mv810 -O2 -fno-builtin -Wall -msda=0 -c "$@" game.c -o game.o; v810-as start.s -o start.o
v810-ld -T pcfx.x start.o game.o $(v810-gcc -mv810 -print-libgcc-file-name) -o game.elf -Map map.txt; v810-objcopy -O binary game.elf game.bin; v810-size game.elf | tail -1
python3 disc.py game.bin "$O/PC-FX Benchmark"; python3 rom.py game.bin "$O"; cd /; rm -r "$T"
