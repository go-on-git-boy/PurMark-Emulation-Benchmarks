#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc-m68k-linux-gnu, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../X68000 Benchmark.xdf}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="256 200 64 120 8" BASE=0x10400 DRAW=$C/draw16.c; . $C/m68.sh; python3 -I $H/pack.py p.bin "$O" $H/boot.s; ls -l "$O"
