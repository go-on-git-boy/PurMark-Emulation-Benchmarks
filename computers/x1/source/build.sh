#!/bin/bash
# build.sh [OUT] [-DPART=n] : needs sdcc, python3 with Pillow. -DPART=0 to 3 repeats one scene without an end, for measuring
cd "$(dirname "$0")"; O=$(realpath -m "${1:-../Sharp X1 Benchmark.2d}"); shift || true; C=common; [ -d common ] || C=../common
CODE=0x4060 DATA=0x0100 GEN="256 160 32 96 2"  . $C/zbuild.sh
