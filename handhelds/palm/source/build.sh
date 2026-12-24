#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc-m68k-linux-gnu, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Palm Benchmark.prc}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="160 148 20 88 1" BASE=0 DRAW=$C/draw1.c; . $C/m68.sh; m68k-linux-gnu-as -m68000 --register-prefix-optional $H/load.s -o load.o; m68k-linux-gnu-objcopy -O binary load.o load.bin; python3 -I $H/pack.py p.elf p.bin load.bin "$O"
