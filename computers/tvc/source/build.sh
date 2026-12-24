#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Videoton TVC Benchmark.cas}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=300 CODE=0x1b00 DATA=0xc000 GEN="256 160 32 96 1"  . $C/zbuild.sh
