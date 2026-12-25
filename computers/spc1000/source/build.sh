#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../SPC-1000 Benchmark.tap}"); shift || true; C=common; [ -d common ] || C=../common
ALLOC=${ALLOC:-300} CODE=0x0200 DATA=0x7000 GEN="256 160 32 96 1"  . $C/zbuild.sh
