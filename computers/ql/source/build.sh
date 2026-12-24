#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs gcc-m68k-linux-gnu, gcc, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Sinclair QL Benchmark.rom}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); L=$PWD/lz; [ -d lz ] || L=$(realpath ../../lz); H=$PWD
GEN="512 224 64 134 1" BASE=0x2C000 DRAW=$C/draw1.c; . $C/m68.sh; [ -n "$MAP" ] && $G-nm p.elf > "$MAP"; python3 -I $H/pack.py p.bin "$O" $H $L
