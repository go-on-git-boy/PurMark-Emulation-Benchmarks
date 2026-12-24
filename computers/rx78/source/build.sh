#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Bandai RX-78 Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=300 CODE=0x2100 DATA=0xb000 GEN="192 160 24 96 1"  . $C/zbuild.sh
