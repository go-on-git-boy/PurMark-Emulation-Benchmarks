#!/bin/bash
# build.sh [OUT] [-DPART=n] [-DTIMES] : needs sdcc, gcc, python3 with Pillow
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../NEC PC-6001 Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
export FONT=1; [ -d lz ] && L=lz || L=../../lz; export LZ=$(realpath $L)
ALLOC=3000 CODE=0x9a80 DATA=0xec00 GEN="128 80 64 48 1" . $C/zbuild.sh
