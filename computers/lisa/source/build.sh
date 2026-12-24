#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs gcc-m68k-linux-gnu, python3 with Pillow
set -e; cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Apple Lisa Benchmark.dc42}"); shift || true; C=$PWD/common; [ -d common ] || C=$(realpath ../common); H=$PWD
GEN="640 320 80 192 1" BASE=0x20000 CLOCK=31836 DRAW=$C/draw1.c; . $C/m68.sh; [ -n "$MAP" ] && $G-nm p.elf > "$MAP"; python3 -I $H/pack.py p.bin "$O"
