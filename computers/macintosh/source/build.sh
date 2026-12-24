#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc-m68k-linux-gnu, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Macintosh Benchmark.dsk}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="512 320 64 192 1" BASE=0x40000 DRAW=$C/draw1.c; . $C/m68.sh; python3 -I $H/pack.py p.bin "$O" $H/boot.s; ls -l "$O"
