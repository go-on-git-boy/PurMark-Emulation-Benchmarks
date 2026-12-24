#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, gcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Mattel Aquarius Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
[ -d lz ] && L=lz || L=../../lz; export LZ=$(realpath $L)
ALLOC=3000 CODE=0x4080 DATA=0xa000 GEN="80 72 40 42 1" . $C/zbuild.sh
