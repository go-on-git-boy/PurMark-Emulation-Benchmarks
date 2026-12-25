#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Hector Benchmark.bin}"); shift || true; C=common; [ -d common ] || C=../common
export THIN=1; ALLOC=${ALLOC:-300} CODE=0x4100 DATA=0xA400 GEN="224 160 28 96 1"  . $C/zbuild.sh
