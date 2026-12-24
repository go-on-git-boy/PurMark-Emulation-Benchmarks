#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs gcc-m68k-linux-gnu, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Amiga Benchmark.adf}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
FAST="--defsym PSTEP=40 $C/fast4.s" GEN="320 180 40 108 4" BASE=0x400 CLOCK=3546895/16; . $C/m68.sh; python3 -I $H/pack.py p.bin "$O" $H/boot.s; ls -l "$O"
